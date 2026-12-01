from __future__ import annotations

import asyncio
import base64
import copy
import hashlib
import json
import logging
import re
import secrets
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

import httpx2
from dotenv import dotenv_values
from vibe.setup.auth.browser_sign_in import BrowserSignInService
from vibe.setup.auth.http_browser_sign_in_gateway import HttpBrowserSignInGateway

from config import AUTH_DIR, DEFAULT_VIBE_ENV, ProxyConfig, atomic_write_json
from vibe_protocol import VIBE_USER_AGENT

logger = logging.getLogger("vibe_proxy.auth")
_ACC_ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
_OAUTH_SESSION_TTL_S = 1800
MAX_PENDING_OAUTH_SESSIONS = 10


class OidcRefreshFailedError(Exception):
    """Raised when an OIDC account's token refresh failed and must be skipped."""


def _fingerprint(secret: str) -> str:
    return hashlib.sha256(secret.encode("utf-8")).hexdigest()[:16]


def _mask_key(key: str | None) -> str:
    if not key:
        return "—"
    if len(key) <= 6:
        return "••••"
    return f"••••{key[-4:]}"


def _decode_jwt_claims(tok: str | None) -> dict[str, Any]:
    if not tok or tok.count(".") < 2:
        return {}
    try:
        part = tok.split(".")[1]
        part += "=" * (-len(part) % 4)
        return json.loads(base64.urlsafe_b64decode(part))
    except Exception:
        return {}


@dataclass
class OAuthSession:
    session_id: str
    mode: str  # "vibe_pkce" | "oidc_device"
    label: str
    status: str = "pending"  # pending | completed | failed | expired
    login_url: str = ""
    user_code: str = ""
    expires_at: float = 0.0
    error: str = ""
    account_id: str = ""
    created_at: float = field(default_factory=time.time)
    _task: asyncio.Task[Any] | None = field(default=None, repr=False)

    def to_public(self) -> dict[str, Any]:
        return {
            "session_id": self.session_id,
            "mode": self.mode,
            "label": self.label,
            "status": self.status,
            "login_url": self.login_url,
            "user_code": self.user_code,
            "expires_at": self.expires_at,
            "error": self.error,
            "account_id": self.account_id,
            "created_at": self.created_at,
        }


class AuthStore:
    def __init__(self, cfg: ProxyConfig, *, on_account_added: Callable[[], None] | None = None) -> None:
        self.cfg = cfg
        self._on_account_added = on_account_added
        self.accounts: dict[str, dict[str, Any]] = {}
        self.oauth_sessions: dict[str, OAuthSession] = {}
        self._oidc_locks: dict[str, asyncio.Lock] = {}
        self._refresh_locks: dict[str, asyncio.Lock] = {}
        self._save_locks: dict[str, asyncio.Lock] = {}
        self._dirty_accounts: set[str] = set()
        self._account_gen: dict[str, int] = {}
        self._tasks: set[asyncio.Task[Any]] = set()
        self._rr_cursor: int = 0
        self._load_all()
        if not self.accounts and self.cfg.auto_import_vibe_env:
            self._auto_import_vibe_env()

    def _track_task(self, task: asyncio.Task[Any]) -> asyncio.Task[Any]:
        self._tasks.add(task)
        task.add_done_callback(self._tasks.discard)
        return task

    async def cancel_background_tasks(self) -> None:
        tasks = list(self._tasks)
        for t in tasks:
            t.cancel()
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
        self._tasks.clear()
        self.flush_dirty()

    def _oidc_lock_for(self, acc_id: str) -> asyncio.Lock:
        lock = self._oidc_locks.get(acc_id)
        if lock is None:
            lock = asyncio.Lock()
            self._oidc_locks[acc_id] = lock
        return lock

    def _refresh_lock_for(self, acc_id: str) -> asyncio.Lock:
        lock = self._refresh_locks.get(acc_id)
        if lock is None:
            lock = asyncio.Lock()
            self._refresh_locks[acc_id] = lock
        return lock

    def _save_lock_for(self, acc_id: str) -> asyncio.Lock:
        lock = self._save_locks.get(acc_id)
        if lock is None:
            lock = asyncio.Lock()
            self._save_locks[acc_id] = lock
        return lock

    def _auth_path(self, acc_id: str) -> Path:
        if not _ACC_ID_RE.match(acc_id):
            raise ValueError(f"Invalid account id: {acc_id!r}")
        return AUTH_DIR / f"{acc_id}.json"

    def _mark_dirty(self, acc_id: str) -> int:
        gen = self._account_gen.get(acc_id, 0) + 1
        self._account_gen[acc_id] = gen
        self._dirty_accounts.add(acc_id)
        return gen

    def _save_account(self, acc: dict[str, Any]) -> None:
        acc_id = acc["id"]
        if self.accounts.get(acc_id) is not acc:
            return
        gen = self._account_gen.get(acc_id, 0)
        atomic_write_json(self._auth_path(acc_id), acc)
        if self.accounts.get(acc_id) is acc and self._account_gen.get(acc_id, 0) == gen:
            self._dirty_accounts.discard(acc_id)

    async def _save_account_async(self, acc: dict[str, Any]) -> None:
        acc_id = acc["id"]
        async with self._save_lock_for(acc_id):
            if self.accounts.get(acc_id) is not acc:
                return
            gen = self._account_gen.get(acc_id, 0)
            snapshot = copy.deepcopy(acc)
            path = self._auth_path(acc_id)
            await asyncio.to_thread(atomic_write_json, path, snapshot)
            if self.accounts.get(acc_id) is acc and self._account_gen.get(acc_id, 0) == gen:
                self._dirty_accounts.discard(acc_id)

    def _schedule_save(self, acc: dict[str, Any]) -> None:
        acc_id = acc["id"]
        self._mark_dirty(acc_id)
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            self._save_account(acc)
            return

        async def _write() -> None:
            try:
                await self._save_account_async(acc)
            except Exception as exc:
                logger.warning("Async account save failed for %s: %s", acc_id, exc)

        self._track_task(loop.create_task(_write()))

    def flush_dirty(self) -> None:
        for acc_id in list(self._dirty_accounts):
            acc = self.accounts.get(acc_id)
            if acc is not None:
                try:
                    self._save_account(acc)
                except Exception as exc:
                    logger.warning("Failed to flush account %s: %s", acc_id, exc)
            else:
                self._dirty_accounts.discard(acc_id)

    async def flush_dirty_async(self) -> None:
        for acc_id in list(self._dirty_accounts):
            acc = self.accounts.get(acc_id)
            if acc is not None:
                try:
                    await self._save_account_async(acc)
                except Exception as exc:
                    logger.warning("Failed to async flush account %s: %s", acc_id, exc)
            else:
                self._dirty_accounts.discard(acc_id)

    def prune_oauth_sessions(self) -> None:
        now = time.time()
        cutoff = now - _OAUTH_SESSION_TTL_S
        for s in self.oauth_sessions.values():
            if s.status == "pending" and s.expires_at > 0 and s.expires_at < now - 60:
                s.status = "expired"
                s.error = s.error or "OAuth session expired"
                if s._task is not None and not s._task.done():
                    s._task.cancel()
        for sid in [k for k, s in self.oauth_sessions.items() if s.created_at < cutoff and s.status != "pending"]:
            self.oauth_sessions.pop(sid, None)

    def _check_pending_oauth_cap(self) -> None:
        self.prune_oauth_sessions()
        pending_count = sum(1 for s in self.oauth_sessions.values() if s.status == "pending")
        if pending_count >= MAX_PENDING_OAUTH_SESSIONS:
            raise ValueError(f"进行中的 OAuth 会话过多（上限 {MAX_PENDING_OAUTH_SESSIONS}），请稍后再试")

    def _load_all(self) -> None:
        if not AUTH_DIR.exists():
            return
        for p in sorted(AUTH_DIR.glob("*.json")):
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
                acc_id = data.get("id") if isinstance(data, dict) else None
                if isinstance(acc_id, str) and _ACC_ID_RE.match(acc_id) and p.stem == acc_id:
                    self.accounts[acc_id] = data
                else:
                    logger.warning("Skipping invalid or mismatched account file %s (id=%r)", p.name, acc_id)
            except Exception as exc:
                logger.warning("Failed to load account file %s: %s", p.name, exc)

    def _auto_import_vibe_env(self) -> None:
        if not DEFAULT_VIBE_ENV.exists():
            return
        env = dotenv_values(DEFAULT_VIBE_ENV)
        key = (env.get("MISTRAL_API_KEY") or "").strip()
        if not key:
            return
        self.add_manual_key(key, label=f"Vibe CLI ({_mask_key(key)})", priority=10)

    @staticmethod
    def _is_vibe_exhausted(acc: dict[str, Any]) -> bool:
        vb = acc.get("vibe_budget")
        if not isinstance(vb, dict):
            return False
        pct = vb.get("usage_percentage")
        return isinstance(pct, (int, float)) and not isinstance(pct, bool) and pct >= 99.9

    def _is_eligible(self, acc: dict[str, Any], now: float | None = None) -> bool:
        now_ts = time.time() if now is None else now
        if not acc.get("enabled", True):
            return False
        if float(acc.get("cooldown_until", 0)) > now_ts:
            return False
        if acc.get("budget_guard_tripped") and self.cfg.budget_guard_auto_pause:
            return False
        if acc.get("type") == "oidc" and acc.get("oidc_api_supported") is False:
            return False
        if self._is_vibe_exhausted(acc):
            vb = acc.get("vibe_budget") or {}
            if not (bool(getattr(self.cfg, "allow_payg_overage", False)) and vb.get("payg_enabled")):
                return False
        return True

    def public_accounts(self) -> list[dict[str, Any]]:
        now = time.time()
        items = []
        for acc in sorted(self.accounts.values(), key=lambda x: (-int(x.get("priority", 0)), x["id"])):
            cooldown_rem = max(0, int(float(acc.get("cooldown_until", 0)) - now))
            expires_at = acc.get("expires_at")
            vb = acc.get("vibe_budget")
            items.append({
                "id": acc["id"],
                "type": acc.get("type", "vibe_pkce"),
                "label": acc.get("label", acc["id"]),
                "masked": _mask_key(acc.get("api_key")) if acc.get("type") != "oidc" else (acc.get("oidc_email") or acc.get("oidc_sub") or "OIDC"),
                "enabled": bool(acc.get("enabled", True)),
                "eligible": self._is_eligible(acc, now),
                "vibe_exhausted": self._is_vibe_exhausted(acc),
                "payg_enabled": bool(vb.get("payg_enabled")) if isinstance(vb, dict) else False,
                "priority": int(acc.get("priority", 0)),
                "plan_type": acc.get("plan_type") or "",
                "plan_name": acc.get("plan_name") or "",
                "customer_id": acc.get("customer_id") or "",
                "vibe_budget": vb,
                "api_budget": acc.get("api_budget"),
                "budget_guard_tripped": bool(acc.get("budget_guard_tripped", False)),
                "budget_guard_note": acc.get("budget_guard_note") or "",
                "cooldown_remaining_s": cooldown_rem,
                "cooldown_reason": acc.get("cooldown_reason") if cooldown_rem > 0 else "",
                "request_count": int(acc.get("request_count", 0)),
                "error_count": int(acc.get("error_count", 0)),
                "oidc_has_refresh": bool(acc.get("refresh_token")),
                "oidc_expires_in_s": max(0, int(expires_at - now)) if isinstance(expires_at, (int, float)) else None,
                "oidc_api_supported": acc.get("oidc_api_supported"),
                "organization_id": acc.get("organization_id") or "",
                "workspace_id": acc.get("workspace_id") or "",
                "updated_at": acc.get("updated_at"),
                "last_budget_at": acc.get("last_budget_at"),
            })
        return items

    def update_account(self, acc_id: str, patch: dict[str, Any]) -> dict[str, Any] | None:
        acc = self.accounts.get(acc_id)
        if not acc:
            return None
        if "enabled" in patch:
            acc["enabled"] = bool(patch["enabled"])
        if "priority" in patch:
            acc["priority"] = int(patch["priority"])
        if "label" in patch and isinstance(patch["label"], str) and patch["label"].strip():
            acc["label"] = patch["label"].strip()[:80]
        if patch.get("reset_guard"):
            acc["budget_guard_tripped"] = False
            acc["budget_guard_note"] = ""
            acc["guard_reset_seq"] = int(acc.get("guard_reset_seq", 0)) + 1
            if isinstance(acc.get("api_budget"), dict):
                acc["last_api_budget_pct"] = acc["api_budget"].get("usage_percentage")
        if patch.get("clear_cooldown"):
            acc["cooldown_until"] = 0.0
            acc["cooldown_reason"] = ""
        if patch.get("reset_stats"):
            acc["request_count"] = 0
            acc["error_count"] = 0
        acc["updated_at"] = time.time()
        self._schedule_save(acc)
        return acc

    def delete_account(self, acc_id: str) -> bool:
        if acc_id not in self.accounts:
            return False
        self.accounts.pop(acc_id, None)
        self._dirty_accounts.discard(acc_id)
        self._account_gen.pop(acc_id, None)
        self._oidc_locks.pop(acc_id, None)
        self._refresh_locks.pop(acc_id, None)
        self._save_locks.pop(acc_id, None)
        try:
            self._auth_path(acc_id).unlink(missing_ok=True)
        except ValueError:
            pass
        return True

    async def delete_account_async(self, acc_id: str) -> bool:
        """Acquire per-account save lock before deleting memory & disk file to prevent zombie resurrection."""
        lock = self._save_lock_for(acc_id)
        async with lock:
            if acc_id not in self.accounts:
                return False
            self.accounts.pop(acc_id, None)
            self._dirty_accounts.discard(acc_id)
            self._account_gen.pop(acc_id, None)
            self._oidc_locks.pop(acc_id, None)
            self._refresh_locks.pop(acc_id, None)
            try:
                path = self._auth_path(acc_id)
                await asyncio.to_thread(path.unlink, missing_ok=True)
            except ValueError:
                pass
            if self._save_locks.get(acc_id) is lock:
                self._save_locks.pop(acc_id, None)
            return True

    def _upsert_manual_key_in_memory(self, api_key: str, label: str = "", priority: int | None = None) -> tuple[dict[str, Any], bool]:
        api_key = api_key.strip()
        fp = _fingerprint(api_key)
        for existing in self.accounts.values():
            if existing.get("fingerprint") == fp:
                existing["api_key"] = api_key
                if label:
                    existing["label"] = label[:80]
                if priority is not None:
                    existing["priority"] = int(priority)
                existing["enabled"] = True
                existing["cooldown_until"] = 0.0
                existing["cooldown_reason"] = ""
                existing["updated_at"] = time.time()
                self._mark_dirty(existing["id"])
                return existing, False
        acc_id = f"vibe_{fp[:8]}"
        acc = {
            "id": acc_id,
            "type": "vibe_pkce",
            "label": (label or f"Vibe Key ({_mask_key(api_key)})")[:80],
            "enabled": True,
            "priority": 10 if priority is None else int(priority),
            "api_key": api_key,
            "fingerprint": fp,
            "plan_type": "CHAT",
            "plan_name": "",
            "customer_id": "",
            "vibe_budget": None,
            "api_budget": None,
            "last_api_budget_pct": None,
            "budget_guard_tripped": False,
            "budget_guard_note": "",
            "has_proxied_traffic": False,
            "cooldown_until": 0.0,
            "cooldown_reason": "",
            "request_count": 0,
            "error_count": 0,
            "created_at": time.time(),
            "updated_at": time.time(),
        }
        self.accounts[acc_id] = acc
        self._mark_dirty(acc_id)
        return acc, True

    def add_manual_key(self, api_key: str, label: str = "", priority: int | None = None) -> dict[str, Any]:
        acc, _is_new = self._upsert_manual_key_in_memory(api_key, label=label, priority=priority)
        self._save_account(acc)
        return acc

    async def add_manual_key_async(self, api_key: str, label: str = "", priority: int | None = None) -> dict[str, Any]:
        acc, _is_new = self._upsert_manual_key_in_memory(api_key, label=label, priority=priority)
        await self._save_account_async(acc)
        if self._on_account_added is not None:
            self._on_account_added()
        return acc

    def mark_proxied_traffic(self, acc_id: str) -> None:
        acc = self.accounts.get(acc_id)
        if not acc or acc.get("has_proxied_traffic"):
            return
        acc["has_proxied_traffic"] = True
        self._mark_dirty(acc_id)

    def mark_cooldown(self, acc_id: str, seconds: float, reason: str) -> None:
        acc = self.accounts.get(acc_id)
        if not acc:
            return
        acc["cooldown_until"] = time.time() + max(0.0, seconds)
        acc["cooldown_reason"] = reason[:200]
        acc["error_count"] = int(acc.get("error_count", 0)) + 1
        acc["updated_at"] = time.time()
        self._schedule_save(acc)

    def record_success(self, acc_id: str) -> None:
        acc = self.accounts.get(acc_id)
        if not acc:
            return
        acc["has_proxied_traffic"] = True
        acc["request_count"] = int(acc.get("request_count", 0)) + 1
        acc["cooldown_until"] = 0.0
        acc["cooldown_reason"] = ""
        acc["updated_at"] = time.time()
        # Batched flush in background loop + graceful shutdown avoids per-request sync disk I/O
        self._mark_dirty(acc_id)

    @staticmethod
    def _vibe_remaining(acc: dict[str, Any]) -> float:
        vb = acc.get("vibe_budget")
        if not isinstance(vb, dict):
            return -1.0
        try:
            limit = float(vb.get("initial_budget") or 0.0)
            pct = float(vb.get("usage_percentage") or 0.0)
            if limit <= 0:
                return -1.0
            return max(0.0, limit * (100.0 - pct) / 100.0)
        except (TypeError, ValueError):
            return -1.0

    @staticmethod
    def _hrw_score(session_id: str, acc_id: str) -> int:
        """64-bit Rendezvous (HRW) score: higher score wins within the same priority/budget tier."""
        return int(hashlib.sha256(f"{session_id}:{acc_id}".encode("utf-8")).hexdigest()[:16], 16)

    def candidate_accounts(self, *, session_id: str | None = None, advance_rr: bool = False) -> list[dict[str, Any]]:
        now = time.time()
        eligible = [acc for acc in self.accounts.values() if self._is_eligible(acc, now)]
        if not eligible:
            return []

        strategy = getattr(self.cfg, "routing_strategy", "sticky_priority") or "sticky_priority"

        if strategy == "most_vibe_budget":
            # Highest remaining Vibe budget first (rounded to 0.01), then priority, then HRW across all tie tiers
            if session_id:
                eligible.sort(
                    key=lambda a: (
                        -round(self._vibe_remaining(a), 2),
                        -int(a.get("priority", 0)),
                        -self._hrw_score(session_id, a["id"]),
                        a["id"],
                    )
                )
            else:
                eligible.sort(key=lambda a: (-round(self._vibe_remaining(a), 2), -int(a.get("priority", 0)), a["id"]))
            return eligible

        if strategy == "round_robin":
            eligible.sort(key=lambda a: (-int(a.get("priority", 0)), a["id"]))
            if len(eligible) > 1 and advance_rr:
                cursor = self._rr_cursor
                self._rr_cursor += 1
                rotated: list[dict[str, Any]] = []
                i = 0
                while i < len(eligible):
                    prio = int(eligible[i].get("priority", 0))
                    j = i + 1
                    while j < len(eligible) and int(eligible[j].get("priority", 0)) == prio:
                        j += 1
                    tier = eligible[i:j]
                    if len(tier) > 1:
                        off = cursor % len(tier)
                        tier = tier[off:] + tier[:off]
                    rotated.extend(tier)
                    i = j
                return rotated
            return eligible

        # Default sticky_priority: priority desc, then HRW across every priority tier for consistent failover
        if session_id:
            eligible.sort(
                key=lambda a: (-int(a.get("priority", 0)), -self._hrw_score(session_id, a["id"]), a["id"])
            )
            return eligible

        eligible.sort(key=lambda a: (-int(a.get("priority", 0)), a["id"]))
        if len(eligible) > 1 and advance_rr:
            top_prio = int(eligible[0].get("priority", 0))
            top_group = [a for a in eligible if int(a.get("priority", 0)) == top_prio]
            rest = eligible[len(top_group):]
            if len(top_group) > 1:
                idx = self._rr_cursor % len(top_group)
                self._rr_cursor += 1
                top_group = top_group[idx:] + top_group[:idx]
            eligible = top_group + rest
        return eligible

    async def auth_headers_for(self, acc: dict[str, Any], client: httpx2.AsyncClient) -> dict[str, str]:
        if acc.get("type") == "oidc":
            ok = await self.ensure_oidc_fresh(acc, client)
            if not ok:
                raise OidcRefreshFailedError(acc.get("cooldown_reason") or "OIDC token refresh failed")
            headers = {"Authorization": f"Bearer {acc.get('id_token', '')}"}
            if acc.get("organization_id"):
                headers["x-external-organization-id"] = acc["organization_id"]
            if acc.get("workspace_id"):
                headers["x-external-workspace-id"] = acc["workspace_id"]
            return headers
        return {"Authorization": f"Bearer {acc.get('api_key', '')}"}

    async def ensure_oidc_fresh(self, acc: dict[str, Any], client: httpx2.AsyncClient, force: bool = False) -> bool:
        if acc.get("type") != "oidc":
            return True
        now = time.time()
        if not force and float(acc.get("expires_at") or 0) > now + 120:
            return True
        acc_id = acc["id"]
        async with self._oidc_lock_for(acc_id):
            if self.accounts.get(acc_id) is not acc:
                return False
            now = time.time()
            if not force and float(acc.get("expires_at") or 0) > now + 120:
                return True
            refresh_token = acc.get("refresh_token")
            if not refresh_token:
                acc["cooldown_until"] = time.time() + 300
                acc["cooldown_reason"] = "OIDC missing refresh_token; re-login required"
                self._mark_dirty(acc_id)
                await self._save_account_async(acc)
                return False
            try:
                r = await client.post(
                    f"{self.cfg.oidc_issuer.rstrip('/')}/oauth2/token",
                    data={
                        "grant_type": "refresh_token",
                        "refresh_token": refresh_token,
                        "client_id": acc.get("client_id") or self.cfg.oidc_client_id,
                    },
                    timeout=20,
                )
            except (httpx2.HTTPError, OSError) as exc:
                if self.accounts.get(acc_id) is acc:
                    acc["cooldown_until"] = time.time() + 60
                    acc["cooldown_reason"] = f"OIDC refresh network error: {str(exc)[:140]}"
                    self._mark_dirty(acc_id)
                    await self._save_account_async(acc)
                logger.warning("OIDC refresh network error for %s: %s", acc_id, exc)
                return False
            if self.accounts.get(acc_id) is not acc:
                return False
            if r.status_code != 200:
                acc["cooldown_until"] = time.time() + 300
                acc["cooldown_reason"] = f"OIDC refresh failed: HTTP {r.status_code}"
                self._mark_dirty(acc_id)
                await self._save_account_async(acc)
                logger.warning("OIDC refresh failed for %s: HTTP %s", acc_id, r.status_code)
                return False
            try:
                body = r.json()
                if not isinstance(body, dict):
                    raise ValueError("OIDC token response is not a JSON object")
            except (ValueError, TypeError) as exc:
                acc["cooldown_until"] = time.time() + 60
                acc["cooldown_reason"] = f"OIDC refresh invalid JSON: {str(exc)[:140]}"
                self._mark_dirty(acc_id)
                await self._save_account_async(acc)
                logger.warning("OIDC refresh invalid JSON for %s: %s", acc_id, exc)
                return False
            if body.get("id_token"):
                acc["id_token"] = body["id_token"]
            if body.get("access_token"):
                acc["access_token"] = body["access_token"]
            if body.get("refresh_token"):
                acc["refresh_token"] = body["refresh_token"]
            try:
                expires_in = max(60, int(body.get("expires_in") or 900))
            except (TypeError, ValueError):
                expires_in = 900
            acc["expires_at"] = time.time() + expires_in
            acc["updated_at"] = time.time()
            self._mark_dirty(acc_id)
            await self._save_account_async(acc)
            return True

    async def refresh_account_status(self, acc_id: str, client: httpx2.AsyncClient) -> dict[str, Any] | None:
        async with self._refresh_lock_for(acc_id):
            acc = self.accounts.get(acc_id)
            if not acc:
                return None
            reset_seq_before = int(acc.get("guard_reset_seq", 0))
            try:
                headers = await self.auth_headers_for(acc, client)
            except OidcRefreshFailedError:
                return None
            headers["user-agent"] = VIBE_USER_AGENT

            try:
                if acc.get("type") == "oidc":
                    if acc.get("access_token"):
                        ru = await client.get(
                            f"{self.cfg.oidc_issuer.rstrip('/')}/userinfo",
                            headers={"Authorization": f"Bearer {acc['access_token']}"},
                            timeout=15,
                        )
                        if ru.status_code == 200:
                            u = ru.json()
                            acc["oidc_email"] = u.get("email") or acc.get("oidc_email") or ""
                            acc["oidc_sub"] = u.get("sub") or acc.get("oidc_sub") or ""
                    rw = await client.get(
                        f"{self.cfg.api_base.rstrip('/')}/users/me/workspaces",
                        params={"limit": 50, "offset": 0},
                        headers=headers,
                        timeout=15,
                    )
                    if rw.status_code == 200:
                        acc["oidc_api_supported"] = True
                        ws = rw.json().get("workspaces") or []
                        if ws:
                            acc["organization_id"] = ws[0].get("organization_id", "")
                            acc["workspace_id"] = ws[0].get("id", "")
                    elif rw.status_code == 401:
                        acc["oidc_api_supported"] = False
                else:
                    rw = await client.get(
                        f"{self.cfg.console_base.rstrip('/')}/api/vibe/whoami",
                        headers=headers,
                        timeout=15,
                    )
                    if rw.status_code == 200:
                        w = rw.json()
                        acc["plan_type"] = w.get("plan_type") or acc.get("plan_type") or "CHAT"
                        acc["plan_name"] = w.get("plan_name") or acc.get("plan_name") or ""
                        acc["customer_id"] = w.get("customer_id") or acc.get("customer_id") or ""
            except Exception as exc:
                logger.warning("Account identity check failed for %s: %s", acc_id, exc)

            try:
                rb = await client.get(
                    f"{self.cfg.api_base.rstrip('/')}/billing/budget",
                    headers=headers,
                    timeout=15,
                )
                if rb.status_code == 200:
                    b = rb.json()
                    acc["vibe_budget"] = b.get("vibe_budget")
                    acc["api_budget"] = b.get("api_budget")
                    acc["last_budget_at"] = time.time()
                    if acc.get("type") == "oidc":
                        acc["oidc_api_supported"] = True

                    new_api_pct = (b.get("api_budget") or {}).get("usage_percentage")
                    prev_api_pct = acc.get("last_api_budget_pct")
                    has_traffic = bool(acc.get("has_proxied_traffic")) or int(acc.get("request_count", 0)) > 0
                    # Skip tripping guard if admin explicitly reset guard while this check was in-flight
                    if (
                        int(acc.get("guard_reset_seq", 0)) == reset_seq_before
                        and self.cfg.budget_guard_enabled
                        and isinstance(new_api_pct, (int, float)) and not isinstance(new_api_pct, bool)
                        and isinstance(prev_api_pct, (int, float)) and not isinstance(prev_api_pct, bool)
                        and new_api_pct > prev_api_pct + 1e-9
                        and has_traffic
                    ):
                        acc["budget_guard_tripped"] = True
                        acc["budget_guard_note"] = f"API 额度池意外增长: {prev_api_pct:.6f}% -> {new_api_pct:.6f}%"
                        logger.error("Budget Guard tripped for %s: %s", acc_id, acc["budget_guard_note"])
                    if isinstance(new_api_pct, (int, float)) and not isinstance(new_api_pct, bool):
                        acc["last_api_budget_pct"] = new_api_pct
            except Exception as exc:
                logger.warning("Budget refresh failed for %s: %s", acc_id, exc)

            # Prevent zombie resurrection if account was deleted during network awaits
            if self.accounts.get(acc_id) is not acc:
                return None
            acc["updated_at"] = time.time()
            self._mark_dirty(acc_id)
            await self._save_account_async(acc)
            return acc

    async def refresh_all_accounts(self, client: httpx2.AsyncClient) -> None:
        self.prune_oauth_sessions()
        for acc_id in list(self.accounts.keys()):
            try:
                await self.refresh_account_status(acc_id, client)
            except Exception as exc:
                logger.warning("refresh_all_accounts error for %s: %s", acc_id, exc)

    # ---- OAuth Flow 1: Vibe Console PKCE ----
    async def start_vibe_pkce_login(self, label: str = "") -> OAuthSession:
        self._check_pending_oauth_cap()
        gw = HttpBrowserSignInGateway(
            self.cfg.console_base.rstrip("/"),
            f"{self.cfg.console_base.rstrip('/')}/api",
        )
        svc = BrowserSignInService(gw)
        try:
            attempt = await svc.start_attempt()
        except Exception:
            await svc.aclose()
            raise

        sess = OAuthSession(
            session_id=f"vibe_{secrets.token_hex(8)}",
            mode="vibe_pkce",
            label=label.strip()[:80] or "Vibe OAuth",
            status="pending",
            login_url=attempt.sign_in_url,
            expires_at=attempt.expires_at.timestamp(),
        )
        self.oauth_sessions[sess.session_id] = sess

        async def _runner() -> None:
            try:
                wait_s = max(30.0, sess.expires_at - time.time() + 30.0) if sess.expires_at > 0 else 900.0
                api_key = await asyncio.wait_for(svc.complete_attempt(attempt), timeout=wait_s)
                acc = await self.add_manual_key_async(api_key, label=label.strip())
                async with httpx2.AsyncClient(timeout=20) as c:
                    await self.refresh_account_status(acc["id"], c)
                sess.account_id = acc["id"]
                sess.status = "completed"
            except asyncio.TimeoutError:
                sess.status = "expired"
                sess.error = "OAuth session expired"
            except asyncio.CancelledError:
                if sess.status == "pending":
                    sess.status = "failed"
                    sess.error = "Cancelled"
                raise
            except Exception as exc:
                sess.status = "failed"
                sess.error = str(exc)
                logger.warning("Vibe PKCE OAuth failed (%s): %s", sess.session_id, exc)
            finally:
                await svc.aclose()

        sess._task = self._track_task(asyncio.create_task(_runner()))
        return sess

    # ---- OAuth Flow 2: OIDC Device Flow (RFC 8628) ----
    async def start_oidc_device_login(self, label: str = "") -> OAuthSession:
        self._check_pending_oauth_cap()
        async with httpx2.AsyncClient(timeout=20) as c:
            r = await c.post(
                f"{self.cfg.oidc_issuer.rstrip('/')}/oauth2/device/auth",
                data={
                    "client_id": self.cfg.oidc_client_id,
                    "scope": "openid offline_access email profile",
                    "audience": self.cfg.oidc_audience,
                },
            )
            r.raise_for_status()
            data = r.json()

        device_code = data["device_code"]
        interval = max(int(data.get("interval") or 5), 3)
        expires_in = int(data.get("expires_in") or 600)
        sess = OAuthSession(
            session_id=f"oidc_{secrets.token_hex(8)}",
            mode="oidc_device",
            label=label.strip()[:80] or "OIDC Account",
            status="pending",
            login_url=data.get("verification_uri_complete") or data.get("verification_uri") or "",
            user_code=data.get("user_code") or "",
            expires_at=time.time() + expires_in,
        )
        self.oauth_sessions[sess.session_id] = sess

        async def _runner() -> None:
            nonlocal interval
            try:
                async with httpx2.AsyncClient(timeout=20) as c:
                    net_errs = 0
                    while time.time() < sess.expires_at:
                        await asyncio.sleep(interval)
                        try:
                            rt = await c.post(
                                f"{self.cfg.oidc_issuer.rstrip('/')}/oauth2/token",
                                data={
                                    "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
                                    "device_code": device_code,
                                    "client_id": self.cfg.oidc_client_id,
                                },
                            )
                            net_errs = 0
                        except (httpx2.HTTPError, OSError) as exc:
                            net_errs += 1
                            logger.warning("OIDC poll transient error (%d/5): %s", net_errs, exc)
                            if net_errs >= 5:
                                raise
                            continue
                        ct = rt.headers.get("content-type", "").lower()
                        try:
                            body = rt.json() if "application/json" in ct else {}
                            if not isinstance(body, dict):
                                body = {}
                        except ValueError:
                            body = {}
                        if rt.status_code == 200 and body.get("id_token"):
                            claims = _decode_jwt_claims(body["id_token"])
                            sub = claims.get("sub") or secrets.token_hex(6)
                            acc_id = f"oidc_{_fingerprint(sub)[:8]}"
                            existing = self.accounts.get(acc_id)
                            now = time.time()
                            try:
                                expires_in = max(60, int(body.get("expires_in") or 900))
                            except (TypeError, ValueError):
                                expires_in = 900
                            if existing:
                                existing["id_token"] = body["id_token"]
                                existing["access_token"] = body.get("access_token", "")
                                if body.get("refresh_token"):
                                    existing["refresh_token"] = body["refresh_token"]
                                existing["expires_at"] = now + expires_in
                                if label.strip():
                                    existing["label"] = label.strip()[:80]
                                existing["enabled"] = True
                                existing["oidc_api_supported"] = None
                                existing["cooldown_until"] = 0.0
                                existing["cooldown_reason"] = ""
                                existing["updated_at"] = now
                                acc = existing
                            else:
                                acc = {
                                    "id": acc_id,
                                    "type": "oidc",
                                    "label": (label.strip() or f"OIDC ({claims.get('given_name') or sub[:8]})")[:80],
                                    "enabled": True,
                                    "priority": 5,
                                    "issuer": self.cfg.oidc_issuer,
                                    "client_id": self.cfg.oidc_client_id,
                                    "audience": self.cfg.oidc_audience,
                                    "id_token": body["id_token"],
                                    "access_token": body.get("access_token", ""),
                                    "refresh_token": body.get("refresh_token", ""),
                                    "expires_at": now + expires_in,
                                    "oidc_sub": sub,
                                    "oidc_email": "",
                                    "oidc_api_supported": None,
                                    "organization_id": "",
                                    "workspace_id": "",
                                    "plan_type": "CHAT",
                                    "plan_name": "OIDC",
                                    "vibe_budget": None,
                                    "api_budget": None,
                                    "last_api_budget_pct": None,
                                    "budget_guard_tripped": False,
                                    "budget_guard_note": "",
                                    "has_proxied_traffic": False,
                                    "cooldown_until": 0.0,
                                    "cooldown_reason": "",
                                    "request_count": 0,
                                    "error_count": 0,
                                    "created_at": now,
                                    "updated_at": now,
                                }
                                self.accounts[acc_id] = acc
                            self._mark_dirty(acc_id)
                            await self._save_account_async(acc)
                            if self._on_account_added is not None:
                                self._on_account_added()
                            await self.refresh_account_status(acc_id, c)
                            sess.account_id = acc_id
                            sess.status = "completed"
                            return
                        err = body.get("error", "")
                        if err == "authorization_pending":
                            continue
                        if err == "slow_down":
                            interval += 5
                            continue
                        sess.status = "failed"
                        sess.error = f"{err}: {body.get('error_description', rt.text[:200])}"
                        return
                sess.status = "expired"
                sess.error = "Device authorization timed out"
            except asyncio.CancelledError:
                if sess.status == "pending":
                    sess.status = "failed"
                    sess.error = "Cancelled"
                raise
            except Exception as exc:
                sess.status = "failed"
                sess.error = str(exc)
                logger.warning("OIDC device OAuth failed (%s): %s", sess.session_id, exc)

        sess._task = self._track_task(asyncio.create_task(_runner()))
        return sess
