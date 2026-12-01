from __future__ import annotations

import asyncio
import base64
import hashlib
import hmac
import ipaddress
import json
import logging
import re
import secrets
import time
from collections import deque
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Any, AsyncIterator
from urllib.parse import urlsplit

import anyio
import httpx2
import uvicorn
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import HTMLResponse, JSONResponse, Response, StreamingResponse
from starlette.routing import Route
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from admin_ui import ADMIN_HTML
from auth_store import AuthStore, OidcRefreshFailedError
from config import (
    BASE_DIR,
    ROUTING_STRATEGIES,
    ProxyConfig,
    atomic_write_json,
    hash_password,
    is_placeholder_secret,
    load_or_init_config,
    normalize_admin_path,
    save_config,
    verify_password,
)
from vibe_protocol import (
    VIBE_USER_AGENT,
    VIBE_VERSION,
    SSECompletionAggregator,
    UpstreamStreamError,
    normalize_upstream_response,
    normalize_upstream_sse_chunk,
    prepare_vibe_request,
    verify_vibe_compat,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)
logger = logging.getLogger("vibe_proxy")

EXCLUDED_MODEL_KEYWORDS = (
    "embed", "ocr", "moderation", "voxtral", "tts", "transcribe", "audio",
)
SESSION_COOKIE_NAME = "vp_session"
MAX_LOGIN_FAILURES = 5
LOGIN_LOCKOUT_S = 60
LOGIN_ATTEMPT_TTL_S = 600
MAX_LOGIN_TRACKED_IPS = 4096
MAX_AUTH_BODY_BYTES = 4096
MAX_ADMIN_BODY_BYTES = 64 * 1024
MAX_FAILOVER_ACCOUNTS = 4
MAX_PASSWORD_BYTES = 256
_PROXY_KEY_RE = re.compile(r"^[A-Za-z0-9._~:/+-]{12,128}$")


def _safe_compare_digest(a: str, b: str) -> bool:
    """UTF-8 constant-time comparison that never raises TypeError on non-ASCII strings."""
    return secrets.compare_digest(a.encode("utf-8"), b.encode("utf-8"))


def _mask_proxy_key(k: str) -> str:
    if not k or len(k) < 12:
        return "••••"
    return f"{k[:10]}••••{k[-4:]}"
REVOKED_SESSIONS_FILE = BASE_DIR / ".revoked_sessions.json"
ADMIN_BASE_SECURITY_HEADERS = {
    "Cache-Control": "no-store",
    "X-Robots-Tag": "noindex, nofollow",
    "X-Frame-Options": "DENY",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
}


def _admin_security_headers(nonce: str) -> dict[str, str]:
    return {
        **ADMIN_BASE_SECURITY_HEADERS,
        "Content-Security-Policy": (
            f"default-src 'self'; script-src 'nonce-{nonce}'; style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data:; font-src 'self' data:; connect-src 'self'; "
            "frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
        ),
    }


class SafeStreamingResponse(StreamingResponse):
    """Ensure async generator body_iterator is deterministically closed on client disconnect."""

    async def stream_response(self, send: Send) -> None:
        try:
            await super().stream_response(send)
        finally:
            aclose = getattr(self.body_iterator, "aclose", None)
            if callable(aclose):
                with anyio.CancelScope(shield=True):
                    try:
                        await aclose()
                    except Exception:
                        pass


class ScopedCORSMiddleware:
    """Apply permissive CORS strictly to OpenAI API (/v1/*) and /health, never to Admin Panel."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        path = scope.get("path", "")
        if not (path == "/health" or path == "/v1" or path.startswith("/v1/")):
            await self.app(scope, receive, send)
            return

        if scope.get("method") == "OPTIONS":
            req_headers = "*"
            for k, v in scope.get("headers") or []:
                if k.lower() == b"access-control-request-headers" and v:
                    req_headers = v.decode("latin-1")
                    break
            resp = Response(
                status_code=204,
                headers={
                    "Access-Control-Allow-Origin": "*",
                    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
                    "Access-Control-Allow-Headers": req_headers,
                    "Access-Control-Max-Age": "600",
                },
            )
            await resp(scope, receive, send)
            return

        async def send_with_cors(message: Message) -> None:
            if message["type"] == "http.response.start":
                headers = list(message.get("headers", []))
                headers.append((b"access-control-allow-origin", b"*"))
                message["headers"] = headers
            await send(message)

        await self.app(scope, receive, send_with_cors)


SESSION_SHORT_TTL_S = 12 * 3600
MAX_REVOKED_NONCES = 2048


class SessionManager:
    """Stateless HMAC-signed session tokens with persisted session_epoch revocation.

    Survives process/server restarts while still supporting:
    - Immediate single-session logout (in-memory revoked nonce set until expiry)
    - Immediate global logout / password change revocation (persisted session_epoch bump)
    - Remember-me (persistent cookie) vs browser-session cookie + sliding renewal
    """

    def __init__(self, cfg_ref: ProxyConfig) -> None:
        self._cfg = cfg_ref
        self._secret = cfg_ref.session_secret.encode("utf-8")
        # nonce -> exp_ts for immediate single-device logout (persisted across restarts)
        self._revoked_nonces: dict[str, int] = {}
        self._load_revoked()
        # client_ip -> (fail_count, locked_until, last_seen)
        self._login_attempts: dict[str, tuple[int, float, float]] = {}
        self._ip_locks: dict[str, asyncio.Lock] = {}
        self.pw_semaphore = asyncio.Semaphore(2)

    def _load_revoked(self) -> None:
        if not REVOKED_SESSIONS_FILE.exists():
            return
        try:
            raw = json.loads(REVOKED_SESSIONS_FILE.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                now = int(time.time())
                self._revoked_nonces = {
                    str(k): int(v) for k, v in raw.items()
                    if isinstance(v, (int, float)) and int(v) > now
                }
        except Exception as exc:
            logger.warning("Failed to load revoked sessions: %s", exc)

    def _persist_revoked(self) -> None:
        try:
            if not self._revoked_nonces:
                REVOKED_SESSIONS_FILE.unlink(missing_ok=True)
            else:
                atomic_write_json(REVOKED_SESSIONS_FILE, dict(self._revoked_nonces))
        except Exception as exc:
            logger.warning("Failed to persist revoked sessions: %s", exc)

    def ip_lock(self, ip: str) -> asyncio.Lock:
        lock = self._ip_locks.get(ip)
        if lock is None:
            if len(self._ip_locks) >= MAX_LOGIN_TRACKED_IPS:
                # Evict unlocked stale entries
                for k in list(self._ip_locks.keys()):
                    if not self._ip_locks[k].locked():
                        self._ip_locks.pop(k, None)
                        if len(self._ip_locks) < MAX_LOGIN_TRACKED_IPS:
                            break
            lock = asyncio.Lock()
            self._ip_locks[ip] = lock
        return lock

    def _ttl_for(self, remember: bool) -> int:
        if remember:
            return max(3600, int(self._cfg.remember_ttl_s or 30 * 86400))
        return max(1800, int(self._cfg.session_ttl_s or SESSION_SHORT_TTL_S))

    def _prune_revoked(self, now: int) -> None:
        stale = [n for n, exp in self._revoked_nonces.items() if exp <= now]
        for n in stale:
            self._revoked_nonces.pop(n, None)

    def create(self, *, remember: bool = True) -> tuple[str, int | None]:
        now = int(time.time())
        ttl = self._ttl_for(remember)
        payload = {
            "e": now + ttl,
            "v": int(self._cfg.session_epoch),
            "r": 1 if remember else 0,
            "n": secrets.token_hex(8),
        }
        raw = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        b64 = base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")
        sig = hmac.new(self._secret, b64.encode("ascii"), hashlib.sha256).hexdigest()
        return f"{b64}.{sig}", (ttl if remember else None)

    def verify(self, cookie_val: str | None) -> dict[str, Any] | None:
        if not cookie_val or not cookie_val.isascii() or "." not in cookie_val:
            return None
        b64, sig = cookie_val.rsplit(".", 1)
        expected = hmac.new(self._secret, b64.encode("ascii"), hashlib.sha256).hexdigest()
        if not _safe_compare_digest(sig, expected):
            return None
        try:
            pad = "=" * (-len(b64) % 4)
            payload = json.loads(base64.urlsafe_b64decode(b64 + pad))
            if not isinstance(payload, dict):
                return None
            exp = int(payload.get("e", 0))
            ver = int(payload.get("v", 0))
            nonce = str(payload.get("n", ""))
        except Exception:
            return None
        now = int(time.time())
        if ver != int(self._cfg.session_epoch) or exp <= now or not nonce:
            return None
        self._prune_revoked(now)
        if nonce in self._revoked_nonces:
            return None
        return payload

    def validate(self, cookie_val: str | None) -> bool:
        return self.verify(cookie_val) is not None

    def needs_renewal(self, payload: dict[str, Any] | None) -> bool:
        if not payload:
            return False
        remember = bool(payload.get("r"))
        ttl = self._ttl_for(remember)
        remaining = int(payload.get("e", 0)) - int(time.time())
        return 0 < remaining < (ttl // 2)

    def revoke(self, cookie_val: str | None) -> None:
        payload = self.verify(cookie_val)
        if payload:
            nonce = str(payload.get("n", ""))
            exp = int(payload.get("e", 0))
            now = int(time.time())
            if nonce and exp > now:
                self._prune_revoked(now)
                if len(self._revoked_nonces) >= MAX_REVOKED_NONCES:
                    # Rotate global epoch instead of evicting oldest revoked nonce (prevents cookie resurrection)
                    self.revoke_all()
                    return
                self._revoked_nonces[nonce] = exp
                self._persist_revoked()

    def revoke_all(self) -> None:
        self._cfg.session_epoch = max(1, int(self._cfg.session_epoch)) + 1
        self._revoked_nonces.clear()
        self._persist_revoked()
        save_config(self._cfg)

    def _prune_attempts(self, now: float) -> None:
        stale = [
            ip for ip, (_, locked_until, last_seen) in self._login_attempts.items()
            if locked_until <= now and (now - last_seen) > LOGIN_ATTEMPT_TTL_S
        ]
        for ip in stale:
            self._login_attempts.pop(ip, None)
        while len(self._login_attempts) >= MAX_LOGIN_TRACKED_IPS:
            oldest_ip = min(self._login_attempts.items(), key=lambda kv: kv[1][2])[0]
            self._login_attempts.pop(oldest_ip, None)

    def check_rate_limit(self, ip: str) -> int:
        now = time.time()
        self._prune_attempts(now)
        entry = self._login_attempts.get(ip)
        if not entry:
            return 0
        _, locked_until, _ = entry
        if locked_until > now:
            return int(locked_until - now) + 1
        if locked_until > 0 and locked_until <= now:
            self._login_attempts.pop(ip, None)
        return 0

    def record_failure(self, ip: str) -> int:
        now = time.time()
        self._prune_attempts(now)
        count, _, _ = self._login_attempts.get(ip, (0, 0.0, now))
        count += 1
        if count >= MAX_LOGIN_FAILURES:
            self._login_attempts[ip] = (count, now + LOGIN_LOCKOUT_S, now)
            return LOGIN_LOCKOUT_S
        self._login_attempts[ip] = (count, 0.0, now)
        return 0

    def clear_failures(self, ip: str) -> None:
        self._login_attempts.pop(ip, None)


class ProxyRuntime:
    def __init__(self, cfg: ProxyConfig) -> None:
        self.cfg = cfg
        self.store = AuthStore(cfg, on_account_added=self._on_account_added)
        self.sessions = SessionManager(cfg)
        self.client: httpx2.AsyncClient | None = None
        self.logs: deque[dict[str, Any]] = deque(maxlen=cfg.max_log_entries)
        self.models_cache: list[dict[str, Any]] = []
        self.model_aliases: dict[str, str] = {}
        self.models_cached_at: float = 0.0
        self._models_lock = asyncio.Lock()
        self._models_refresh_task: asyncio.Task[Any] | None = None
        self._last_post_budget_check: dict[str, float] = {}
        self._tasks: set[asyncio.Task[Any]] = set()
        self._bg_task: asyncio.Task[None] | None = None
        self.started_at: float = time.time()
        self._log_seq: int = 0

    def _track_task(self, task: asyncio.Task[Any]) -> asyncio.Task[Any]:
        self._tasks.add(task)
        task.add_done_callback(self._tasks.discard)
        return task

    def add_log(
        self,
        *,
        model: str,
        account: str,
        stream: bool,
        status: int,
        latency_ms: int,
        ttft_ms: int | None = None,
        session_id: str = "",
        tokens: int | None = None,
        usage: dict[str, Any] | None = None,
        error: str = "",
    ) -> None:
        self._log_seq += 1
        u = usage or {}
        comp_details = u.get("completion_tokens_details") or {}
        prompt_details = u.get("prompt_tokens_details") or {}
        self.logs.appendleft({
            "id": self._log_seq,
            "time": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
            "model": model, "account": account, "stream": stream,
            "status": status,
            "tokens": tokens if tokens is not None else u.get("total_tokens"),
            "prompt_tokens": u.get("prompt_tokens"),
            "completion_tokens": u.get("completion_tokens"),
            "reasoning_tokens": comp_details.get("reasoning_tokens"),
            "cached_tokens": prompt_details.get("cached_tokens"),
            "latency_ms": latency_ms,
            "ttft_ms": ttft_ms,
            "session_id": session_id[:8] if session_id else "",
            "error": error[:500],
        })

    async def _startup_warmup(self) -> None:
        if not self.client:
            return
        try:
            await self.store.refresh_all_accounts(self.client)
            await self.get_models(force=True)
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            logger.warning("Startup warmup error: %s", exc)

    async def start(self) -> None:
        self.client = httpx2.AsyncClient(
            timeout=httpx2.Timeout(self.cfg.request_timeout_s, connect=20.0),
            limits=httpx2.Limits(max_connections=64, max_keepalive_connections=24),
        )
        # Warm up budgets & model catalog asynchronously so uvicorn binds immediately on restart
        self._track_task(asyncio.create_task(self._startup_warmup()))
        self._bg_task = asyncio.create_task(self._background_loop())

    async def stop(self) -> None:
        if self._bg_task:
            self._bg_task.cancel()
            try:
                await self._bg_task
            except asyncio.CancelledError:
                pass
        for t in list(self._tasks):
            t.cancel()
        if self._tasks:
            await asyncio.gather(*list(self._tasks), return_exceptions=True)
        self._tasks.clear()
        await self.store.cancel_background_tasks()
        if self.client:
            await self.client.aclose()

    async def _background_loop(self) -> None:
        last_budget = time.time()
        while True:
            try:
                await asyncio.sleep(30)
                await self.store.flush_dirty_async()
                if not self.client:
                    continue
                for acc in list(self.store.accounts.values()):
                    if acc.get("type") == "oidc" and acc.get("refresh_token"):
                        try:
                            await self.store.ensure_oidc_fresh(acc, self.client)
                        except Exception as exc:
                            logger.warning("Background OIDC refresh error for %s: %s", acc.get("id"), exc)
                if time.time() - last_budget >= self.cfg.budget_poll_interval_s:
                    last_budget = time.time()
                    await self.store.refresh_all_accounts(self.client)
            except asyncio.CancelledError:
                break
            except Exception as exc:
                logger.warning("Background loop error: %s", exc)

    def schedule_post_budget_check(self, acc_id: str) -> None:
        now = time.time()
        if now - self._last_post_budget_check.get(acc_id, 0.0) < 30.0:
            return
        self._last_post_budget_check[acc_id] = now

        async def _check() -> None:
            await asyncio.sleep(10)
            if self.client and acc_id in self.store.accounts:
                try:
                    await self.store.refresh_account_status(acc_id, self.client)
                except Exception as exc:
                    logger.warning("Post-request budget check failed for %s: %s", acc_id, exc)

        self._track_task(asyncio.create_task(_check()))

    def _on_account_added(self) -> None:
        if not self.models_cache:
            self.trigger_models_refresh_bg()

    def trigger_models_refresh_bg(self) -> None:
        if not self.client:
            return
        if self._models_refresh_task and not self._models_refresh_task.done():
            return

        async def _refresh() -> None:
            try:
                await self.get_models(force=True)
            except Exception as exc:
                logger.warning("Background model catalog refresh failed: %s", exc)

        self._models_refresh_task = self._track_task(asyncio.create_task(_refresh()))

    async def get_models(self, force: bool = False, allow_stale: bool = False) -> list[dict[str, Any]]:
        now = time.time()
        is_fresh = bool(self.models_cache) and (now - self.models_cached_at < self.cfg.model_catalog_ttl_s)
        if not force and is_fresh:
            return self.models_cache
        if allow_stale and not force:
            self.trigger_models_refresh_bg()
            return self.models_cache
        if not self.client:
            return self.models_cache

        async with self._models_lock:
            now = time.time()
            if not force and self.models_cache and (now - self.models_cached_at < self.cfg.model_catalog_ttl_s):
                return self.models_cache

            candidates = self.store.candidate_accounts(advance_rr=False)
            if not candidates:
                return self.models_cache

            for acc in candidates:
                try:
                    headers = await self.store.auth_headers_for(acc, self.client)
                except OidcRefreshFailedError:
                    continue
                headers["user-agent"] = VIBE_USER_AGENT
                merged: dict[str, dict[str, Any]] = {}
                alias_map: dict[str, str] = {}
                catalog_ok = False
                created_ts = int(now)

                try:
                    rc = await self.client.get(
                        f"{self.cfg.api_base.rstrip('/')}/model-catalog",
                        params={"surface": "vibe-code"},
                        headers=headers,
                        timeout=15,
                    )
                    if rc.status_code == 200:
                        rc_data = rc.json()
                        if isinstance(rc_data, dict):
                            catalog_ok = True
                            for m in rc_data.get("models") or []:
                                if not isinstance(m, dict):
                                    continue
                                mid = m.get("id")
                                if not mid:
                                    continue
                                merged[mid] = {
                                    "id": mid, "object": "model", "created": created_ts,
                                    "owned_by": m.get("publisher") or "upstream",
                                    "max_context_length": m.get("max_context_length"),
                                    "aliases": m.get("aliases") or [], "source": "vibe-catalog",
                                }
                                for al in m.get("aliases") or []:
                                    if al and al != mid:
                                        alias_map[al] = mid
                except Exception as exc:
                    logger.warning("Failed to fetch model-catalog via %s: %s", acc["id"], exc)

                try:
                    rm = await self.client.get(
                        f"{self.cfg.api_base.rstrip('/')}/models",
                        headers=headers,
                        timeout=15,
                    )
                    if rm.status_code == 200:
                        rm_data = rm.json()
                        if isinstance(rm_data, dict):
                            for m in rm_data.get("data") or []:
                                if not isinstance(m, dict):
                                    continue
                                mid = m.get("id")
                                if not mid or any(k in mid.lower() for k in EXCLUDED_MODEL_KEYWORDS):
                                    continue
                                caps = m.get("capabilities") or {}
                                if isinstance(caps, dict) and caps.get("completion_chat") is False:
                                    continue
                                if mid not in merged:
                                    merged[mid] = {
                                        "id": mid, "object": "model", "created": m.get("created") or created_ts,
                                        "owned_by": m.get("owned_by") or "upstream",
                                        "max_context_length": m.get("max_context_length"),
                                    }
                except Exception as exc:
                    logger.warning("Failed to fetch /v1/models via %s: %s", acc["id"], exc)

                if merged:
                    vibe_first = [v for v in merged.values() if v.get("source") == "vibe-catalog"]
                    others = sorted([v for v in merged.values() if v.get("source") != "vibe-catalog"], key=lambda x: x["id"])
                    self.models_cache = vibe_first + others
                    if catalog_ok:
                        self.model_aliases = alias_map
                    self.models_cached_at = now
                    return self.models_cache

            return self.models_cache


cfg = load_or_init_config()
ADMIN_PATH = normalize_admin_path(cfg.admin_path)
SAFE_ADMIN_PATH_JSON = json.dumps(ADMIN_PATH).replace("<", "\\u003c")
RENDERED_ADMIN_HTML = ADMIN_HTML.replace("__ADMIN_PATH_JSON__", SAFE_ADMIN_PATH_JSON)
runtime = ProxyRuntime(cfg)


@asynccontextmanager
async def lifespan(_app: Starlette) -> AsyncIterator[None]:
    compat = verify_vibe_compat()
    logger.info(
        "vibe runtime compat OK: version=%s ua=%s metadata_fields=%d call_source=%s",
        compat["vibe_version"], compat["user_agent"], compat["metadata_fields"], compat["call_source"],
    )
    await runtime.start()
    try:
        yield
    finally:
        await runtime.stop()


def _normalize_ip(raw: str) -> ipaddress.IPv4Address | ipaddress.IPv6Address | None:
    s = (raw or "").strip()
    if not s:
        return None
    if s.startswith("[") and "]" in s:
        s = s[1:s.index("]")]
    if "%" in s:
        s = s.split("%", 1)[0]
    try:
        ip = ipaddress.ip_address(s)
        if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped is not None:
            return ip.ipv4_mapped
        return ip
    except ValueError:
        return None


def _is_trusted_proxy(ip_str: str, trusted_entries: list[str] | None) -> bool:
    entries = trusted_entries or []
    if not entries:
        return False
    parsed = _normalize_ip(ip_str)
    for entry in entries:
        e = str(entry or "").strip()
        if not e:
            continue
        if parsed is not None:
            if "/" in e:
                try:
                    net = ipaddress.ip_network(e, strict=False)
                    if parsed.version == net.version and parsed in net:
                        return True
                    continue
                except ValueError:
                    pass
            else:
                tp = _normalize_ip(e)
                if tp is not None:
                    if parsed == tp:
                        return True
                    continue
        if ip_str.strip() == e:
            return True
    return False


def _client_ip(request: Request) -> str:
    peer = request.client.host if request.client else "unknown"
    trusted = cfg.trusted_proxies or []
    if _is_trusted_proxy(peer, trusted):
        if cfg.trust_cf_header:
            cf_ip = request.headers.get("cf-connecting-ip", "").strip()
            if cf_ip:
                p_cf = _normalize_ip(cf_ip)
                if p_cf is not None:
                    return str(p_cf)
        xff_list = request.headers.getlist("x-forwarded-for")
        if xff_list:
            # Concatenate all X-Forwarded-For header lines in order, ignore non-IP garbage, strip trusted hops right-to-left
            valid_hops = [
                str(p)
                for part in xff_list
                for h in part.split(",")
                if (p := _normalize_ip(h)) is not None
            ]
            for hop in reversed(valid_hops):
                if not _is_trusted_proxy(hop, trusted):
                    return hop
            if valid_hops:
                return valid_hops[0]
    p_peer = _normalize_ip(peer)
    return str(p_peer) if p_peer is not None else peer


def _extract_bearer(request: Request) -> str:
    auth = request.headers.get("authorization", "")
    if auth.lower().startswith("bearer "):
        return auth[7:].strip()
    return request.headers.get("x-api-key", "").strip()


def _matched_proxy_key(request: Request) -> str | None:
    token = _extract_bearer(request)
    if not token:
        return None
    for k in cfg.proxy_api_keys:
        if _safe_compare_digest(token, k):
            return k
    return None


def _check_proxy_auth(request: Request) -> bool:
    return _matched_proxy_key(request) is not None


def _check_admin_auth(request: Request) -> tuple[bool, int, str]:
    """Returns (authorized, rate_limit_wait_seconds, auth_method: 'cookie' | 'token' | '')."""
    if runtime.sessions.validate(request.cookies.get(SESSION_COOKIE_NAME)):
        return True, 0, "cookie"
    hdr_token = request.headers.get("x-admin-token", "").strip()
    if hdr_token and cfg.admin_token:
        ip = _client_ip(request)
        wait_s = runtime.sessions.check_rate_limit(ip)
        if wait_s > 0:
            return False, wait_s, ""
        if _safe_compare_digest(hdr_token, cfg.admin_token):
            runtime.sessions.clear_failures(ip)
            return True, 0, "token"
        runtime.sessions.record_failure(ip)
    return False, 0, ""


def _check_admin_csrf(request: Request) -> str | None:
    """Reject cross-site / non-JSON browser requests on admin write endpoints."""
    sfs = request.headers.get("sec-fetch-site", "").lower()
    if sfs and sfs not in ("same-origin", "none"):
        return "Forbidden cross-site request"
    origin = request.headers.get("origin", "").strip()
    if origin:
        parsed_origin = urlsplit(origin)
        req_host = request.headers.get("host", "").lower()
        if parsed_origin.netloc.lower() != req_host:
            return "Forbidden cross-origin request"
    ct = request.headers.get("content-type", "").lower()
    if not ct.startswith("application/json"):
        return "Content-Type must be application/json"
    return None


def _require_admin(request: Request, *, check_csrf: bool = False) -> JSONResponse | None:
    ok, wait_s, auth_method = _check_admin_auth(request)
    if wait_s > 0:
        return JSONResponse({"error": f"尝试次数过多，请在 {wait_s} 秒后重试"}, status_code=429)
    if not ok:
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    if check_csrf and auth_method != "token":
        csrf_err = _check_admin_csrf(request)
        if csrf_err:
            return JSONResponse({"error": csrf_err}, status_code=403)
    return None


def _is_https_request(request: Request) -> bool:
    peer = request.client.host if request.client else ""
    forwarded_https = _is_trusted_proxy(peer, cfg.trusted_proxies) and request.headers.get("x-forwarded-proto", "").lower() == "https"
    return request.url.scheme == "https" or forwarded_https


def _set_session_cookie(resp: Response, request: Request, value: str, *, max_age: int | None = None) -> None:
    kwargs: dict[str, Any] = {
        "key": SESSION_COOKIE_NAME,
        "value": value,
        "path": ADMIN_PATH,
        "httponly": True,
        "samesite": "lax",
        "secure": _is_https_request(request),
    }
    if max_age is not None:
        kwargs["max_age"] = max_age
    resp.set_cookie(**kwargs)


def _openai_error(status: int, message: str, err_type: str = "api_error") -> JSONResponse:
    return JSONResponse({"error": {"message": message, "type": err_type, "code": status}}, status_code=status)


def _parse_retry_after(resp: httpx2.Response, default_s: float) -> float:
    raw = resp.headers.get("retry-after", "").strip()
    if raw.isdigit():
        return float(min(max(int(raw), 5), 300))
    return default_s


def _chunk_has_output(chunk: dict[str, Any]) -> bool:
    for ch in chunk.get("choices") or []:
        if not isinstance(ch, dict):
            continue
        delta = ch.get("delta") or {}
        if not isinstance(delta, dict):
            continue
        if delta.get("content") or delta.get("reasoning_content") or delta.get("tool_calls"):
            return True
    return False


# ---- OpenAI-Compatible API Endpoints ----
async def health(_request: Request) -> JSONResponse:
    return JSONResponse({"status": "ok"})


async def list_models(request: Request) -> JSONResponse:
    if not _check_proxy_auth(request):
        return _openai_error(401, "Invalid API key", "authentication_error")
    models = await runtime.get_models()
    return JSONResponse({
        "object": "list",
        "data": [{"id": m["id"], "object": "model", "created": m.get("created", int(time.time())), "owned_by": m.get("owned_by", "upstream")} for m in models],
    })


async def _read_limited_json(request: Request, max_bytes: int) -> tuple[Any | None, JSONResponse | None]:
    cl = request.headers.get("content-length", "").strip()
    if cl.isdigit() and int(cl) > max_bytes:
        return None, _openai_error(413, f"Request body too large (limit {max_bytes // (1024 * 1024)} MB)", "invalid_request_error")
    buf = bytearray()
    async for chunk in request.stream():
        if not chunk:
            continue
        buf.extend(chunk)
        if len(buf) > max_bytes:
            return None, _openai_error(413, f"Request body too large (limit {max_bytes // (1024 * 1024)} MB)", "invalid_request_error")
    try:
        return json.loads(buf), None
    except Exception:
        return None, _openai_error(400, "Invalid JSON request body", "invalid_request_error")


async def chat_completions(request: Request) -> Response:
    matched_key = _matched_proxy_key(request)
    if matched_key is None:
        return _openai_error(401, "Invalid API key", "authentication_error")
    if not runtime.client:
        return _openai_error(503, "Proxy client not initialized")
    max_mb = max(1, min(128, int(cfg.max_request_body_mb or 16)))
    body, body_err = await _read_limited_json(request, max_mb * 1024 * 1024)
    if body_err is not None:
        return body_err
    if not isinstance(body, dict) or not isinstance(body.get("messages"), list) or len(body["messages"]) == 0:
        return _openai_error(400, "'messages' must be a non-empty list", "invalid_request_error")

    incoming_headers = {k.lower(): v for k, v in request.headers.items()}
    is_stream = bool(body.get("stream"))
    tenant_id = hashlib.sha256(matched_key.encode("utf-8")).hexdigest()[:12]
    try:
        upstream_body, vibe_headers, session_id = prepare_vibe_request(
            body, incoming_headers, model_aliases=runtime.model_aliases, tenant_id=tenant_id,
        )
    except Exception as exc:
        return _openai_error(400, f"Invalid request payload: {exc}", "invalid_request_error")

    candidates = runtime.store.candidate_accounts(session_id=session_id, advance_rr=True)
    if not candidates:
        return _openai_error(503, "No active Vibe accounts available.", "service_unavailable")

    candidates = candidates[:MAX_FAILOVER_ACCOUNTS]
    req_model = upstream_body.get("model", "")
    url = f"{cfg.api_base.rstrip('/')}/chat/completions"
    last_status, last_text = 502, "Upstream request failed"
    single_account = len(candidates) == 1

    for acc in candidates:
        t0 = time.monotonic()
        acc_id, acc_label = acc["id"], acc.get("label", acc["id"])
        try:
            auth_headers = await runtime.store.auth_headers_for(acc, runtime.client)
        except OidcRefreshFailedError as exc:
            last_status, last_text = 401, str(exc)
            continue

        resp: httpx2.Response | None = None
        try:
            req_headers = {**vibe_headers, **auth_headers}
            req_obj = runtime.client.build_request("POST", url, headers=req_headers, json=upstream_body)
            runtime.store.mark_proxied_traffic(acc_id)
            resp = await runtime.client.send(req_obj, stream=True)

            # For OIDC accounts on 401, try one forced token refresh before cooling down
            if resp.status_code == 401 and acc.get("type") == "oidc":
                try:
                    await resp.aread()
                finally:
                    await resp.aclose()
                resp = None
                if await runtime.store.ensure_oidc_fresh(acc, runtime.client, force=True):
                    auth_headers = await runtime.store.auth_headers_for(acc, runtime.client)
                    req_headers = {**vibe_headers, **auth_headers}
                    req_obj = runtime.client.build_request("POST", url, headers=req_headers, json=upstream_body)
                    resp = await runtime.client.send(req_obj, stream=True)
                else:
                    last_status, last_text = 401, "OIDC re-authentication required"
                    continue

            if resp.status_code != 200:
                try:
                    err_bytes = await resp.aread()
                finally:
                    await resp.aclose()
                lat = int((time.monotonic() - t0) * 1000)
                last_status = resp.status_code
                last_text = err_bytes.decode("utf-8", errors="replace")[:500]
                runtime.add_log(model=req_model, account=acc_label, stream=is_stream, status=resp.status_code, latency_ms=lat, session_id=session_id, error=last_text)
                if resp.status_code in (401, 402, 403, 429) or resp.status_code >= 500:
                    if resp.status_code == 429:
                        cd = _parse_retry_after(resp, 60.0)
                    elif resp.status_code in (401, 402, 403):
                        cd = 180.0
                    else:
                        cd = 5.0 if single_account else 20.0
                    runtime.store.mark_cooldown(acc_id, cd, f"HTTP {resp.status_code}")
                    continue
                return Response(content=err_bytes, status_code=resp.status_code, media_type=resp.headers.get("content-type", "application/json"))

            if not is_stream:
                ct = resp.headers.get("content-type", "").lower()
                non_stream_ttft: int | None = None
                if "application/json" in ct:
                    try:
                        raw_bytes = await resp.aread()
                    finally:
                        await resp.aclose()
                    lat = int((time.monotonic() - t0) * 1000)
                    data = normalize_upstream_response(json.loads(raw_bytes))
                else:
                    agg = SSECompletionAggregator(fallback_model=req_model)
                    agg_err: UpstreamStreamError | None = None
                    try:
                        async for line in resp.aiter_lines():
                            if not line or not line.startswith("data:"):
                                continue
                            payload_str = line[5:].strip()
                            if payload_str == "[DONE]":
                                break
                            try:
                                raw_chunk = json.loads(payload_str)
                            except Exception:
                                continue
                            try:
                                norm_chunk = agg.feed(raw_chunk)
                            except UpstreamStreamError as exc:
                                agg_err = exc
                                break
                            if non_stream_ttft is None and isinstance(norm_chunk, dict) and _chunk_has_output(norm_chunk):
                                non_stream_ttft = int((time.monotonic() - t0) * 1000)
                    finally:
                        with anyio.CancelScope(shield=True):
                            try:
                                await resp.aclose()
                            except Exception:
                                pass
                    lat = int((time.monotonic() - t0) * 1000)
                    try:
                        if agg_err is not None:
                            raise agg_err
                        data = agg.finalize()
                    except UpstreamStreamError as exc:
                        last_status, last_text = 502, str(exc)
                        runtime.add_log(model=req_model, account=acc_label, stream=False, status=502, latency_ms=lat, ttft_ms=non_stream_ttft, session_id=session_id, error=last_text)
                        runtime.store.mark_cooldown(acc_id, 5.0 if single_account else 15.0, last_text)
                        continue
                runtime.store.record_success(acc_id)
                runtime.add_log(model=req_model, account=acc_label, stream=False, status=200, latency_ms=lat, ttft_ms=non_stream_ttft, session_id=session_id, usage=data.get("usage"))
                runtime.schedule_post_budget_check(acc_id)
                return JSONResponse(data, status_code=200)

            stream_resp = resp

            async def sse_gen() -> AsyncIterator[bytes]:
                last_usage: dict[str, Any] | None = None
                saw_data = False
                saw_finish_reason = False
                completed_ok = False
                sent_err_chunk = False
                stream_err = ""
                cancelled = False
                ttft_ms: int | None = None
                try:
                    async for line in stream_resp.aiter_lines():
                        if not line or not line.startswith("data:"):
                            continue
                        payload_str = line[5:].strip()
                        if payload_str == "[DONE]":
                            completed_ok = True
                            yield b"data: [DONE]\n\n"
                            break
                        saw_data = True
                        try:
                            chunk = json.loads(payload_str)
                            if not isinstance(chunk, dict):
                                yield f"data: {payload_str}\n\n".encode("utf-8")
                                continue
                            if isinstance(chunk.get("error"), dict):
                                stream_err = chunk["error"].get("message") or json.dumps(chunk["error"], ensure_ascii=False)
                                sent_err_chunk = True
                                yield f"data: {payload_str}\n\n".encode("utf-8")
                                continue
                            if isinstance(chunk.get("usage"), dict):
                                last_usage = chunk["usage"]
                            for ch_item in chunk.get("choices") or []:
                                if isinstance(ch_item, dict) and ch_item.get("finish_reason") is not None:
                                    saw_finish_reason = True
                            chunk = normalize_upstream_sse_chunk(chunk)
                            if ttft_ms is None and _chunk_has_output(chunk):
                                ttft_ms = int((time.monotonic() - t0) * 1000)
                            yield f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n".encode("utf-8")
                        except Exception:
                            yield f"data: {payload_str}\n\n".encode("utf-8")
                    if not completed_ok and not stream_err:
                        if saw_finish_reason:
                            completed_ok = True
                            yield b"data: [DONE]\n\n"
                        elif saw_data:
                            stream_err = "Upstream stream truncated before completion"
                except (asyncio.CancelledError, GeneratorExit):
                    cancelled = True
                    raise
                except Exception as exc:
                    stream_err = str(exc)
                    logger.warning("SSE stream interrupted on %s: %s", acc_id, exc)
                finally:
                    with anyio.CancelScope(shield=True):
                        try:
                            await stream_resp.aclose()
                        except Exception:
                            pass
                    lat = int((time.monotonic() - t0) * 1000)
                    if completed_ok and saw_data and not stream_err:
                        runtime.store.record_success(acc_id)
                        runtime.add_log(model=req_model, account=acc_label, stream=True, status=200, latency_ms=lat, ttft_ms=ttft_ms, session_id=session_id, usage=last_usage)
                        runtime.schedule_post_budget_check(acc_id)
                    elif cancelled:
                        runtime.add_log(model=req_model, account=acc_label, stream=True, status=499, latency_ms=lat, ttft_ms=ttft_ms, session_id=session_id, usage=last_usage, error="Client disconnected")
                        if saw_data:
                            runtime.schedule_post_budget_check(acc_id)
                    else:
                        err_msg = stream_err or "Empty upstream stream"
                        runtime.store.mark_cooldown(acc_id, 5.0 if single_account else 15.0, err_msg)
                        runtime.add_log(model=req_model, account=acc_label, stream=True, status=502, latency_ms=lat, ttft_ms=ttft_ms, session_id=session_id, usage=last_usage, error=err_msg)
                        if saw_data:
                            runtime.schedule_post_budget_check(acc_id)
                if not cancelled and not completed_ok:
                    if not sent_err_chunk:
                        err_payload = {"error": {"message": stream_err or "Empty upstream stream", "type": "server_error", "code": 502}}
                        yield f"data: {json.dumps(err_payload, ensure_ascii=False)}\n\n".encode("utf-8")
                    yield b"data: [DONE]\n\n"

            return SafeStreamingResponse(
                sse_gen(), status_code=200, media_type="text/event-stream",
                headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
            )
        except Exception as exc:
            if resp is not None:
                try:
                    await resp.aclose()
                except Exception:
                    pass
            lat = int((time.monotonic() - t0) * 1000)
            last_status, last_text = 502, str(exc)
            runtime.store.mark_cooldown(acc_id, 5.0 if single_account else 15.0, last_text)
            runtime.add_log(model=req_model, account=acc_label, stream=is_stream, status=502, latency_ms=lat, session_id=session_id, error=last_text)
            logger.warning("Upstream request error via %s: %s", acc_id, exc)
            continue

    return _openai_error(last_status, last_text)


# ---- Admin Web UI & Session Auth Endpoints ----
async def admin_page(_request: Request) -> HTMLResponse:
    nonce = secrets.token_urlsafe(16)
    html = RENDERED_ADMIN_HTML.replace("__CSP_NONCE__", nonce, 1)
    return HTMLResponse(html, headers=_admin_security_headers(nonce))


async def _read_small_json(request: Request, max_bytes: int = MAX_AUTH_BODY_BYTES) -> tuple[dict[str, Any] | None, JSONResponse | None]:
    cl = request.headers.get("content-length", "").strip()
    if cl.isdigit() and int(cl) > max_bytes:
        return None, JSONResponse({"error": "请求体过大"}, status_code=413)
    buf = bytearray()
    async for chunk in request.stream():
        if not chunk:
            continue
        buf.extend(chunk)
        if len(buf) > max_bytes:
            return None, JSONResponse({"error": "请求体过大"}, status_code=413)
    try:
        body = json.loads(buf)
    except Exception:
        return None, JSONResponse({"error": "请求格式错误"}, status_code=400)
    if not isinstance(body, dict):
        return None, JSONResponse({"error": "请求格式错误"}, status_code=400)
    return body, None


async def admin_login(request: Request) -> JSONResponse:
    csrf_err = _check_admin_csrf(request)
    if csrf_err:
        return JSONResponse({"error": csrf_err}, status_code=403)
    body, err_resp = await _read_small_json(request)
    if err_resp or body is None:
        return err_resp or JSONResponse({"error": "请求格式错误"}, status_code=400)

    password = str(body.get("password", ""))
    if len(password.encode("utf-8")) > MAX_PASSWORD_BYTES:
        return JSONResponse({"error": "密码长度超出限制"}, status_code=400)
    remember = bool(body.get("remember", True))
    ip = _client_ip(request)

    async with runtime.sessions.ip_lock(ip):
        wait_s = runtime.sessions.check_rate_limit(ip)
        if wait_s > 0:
            return JSONResponse({"error": f"登录失败次数过多，请在 {wait_s} 秒后重试"}, status_code=429)
        async with runtime.sessions.pw_semaphore:
            ok_pass = await asyncio.to_thread(verify_password, password, cfg.admin_password_hash)
        if not ok_pass:
            lock_s = runtime.sessions.record_failure(ip)
            msg = f"密码错误（已触发临时锁定 {lock_s} 秒）" if lock_s else "密码错误"
            return JSONResponse({"error": msg}, status_code=401)
        runtime.sessions.clear_failures(ip)

    tok, max_age = runtime.sessions.create(remember=remember)
    resp = JSONResponse({"ok": True, "remember": remember})
    _set_session_cookie(resp, request, tok, max_age=max_age)
    return resp


async def admin_logout(request: Request) -> JSONResponse:
    csrf_err = _check_admin_csrf(request)
    if csrf_err:
        return JSONResponse({"error": csrf_err}, status_code=403)
    runtime.sessions.revoke(request.cookies.get(SESSION_COOKIE_NAME))
    resp = JSONResponse({"ok": True})
    resp.delete_cookie(
        key=SESSION_COOKIE_NAME,
        path=ADMIN_PATH,
        httponly=True,
        samesite="lax",
        secure=_is_https_request(request),
    )
    return resp


async def admin_revoke_all_sessions(request: Request) -> JSONResponse:
    if err := _require_admin(request, check_csrf=True):
        return err
    cur_payload = runtime.sessions.verify(request.cookies.get(SESSION_COOKIE_NAME))
    remember = bool(cur_payload.get("r")) if cur_payload else True
    runtime.sessions.revoke_all()
    resp = JSONResponse({"ok": True, "session_epoch": cfg.session_epoch})
    if cur_payload is not None:
        tok, max_age = runtime.sessions.create(remember=remember)
        _set_session_cookie(resp, request, tok, max_age=max_age)
    return resp


async def admin_change_password(request: Request) -> JSONResponse:
    if err := _require_admin(request, check_csrf=True):
        return err
    body, err_resp = await _read_small_json(request)
    if err_resp or body is None:
        return err_resp or JSONResponse({"error": "请求格式错误"}, status_code=400)
    old_pw, new_pw = str(body.get("old_password", "")), str(body.get("new_password", ""))
    if len(old_pw.encode("utf-8")) > MAX_PASSWORD_BYTES or len(new_pw.encode("utf-8")) > MAX_PASSWORD_BYTES:
        return JSONResponse({"error": "密码长度超出限制"}, status_code=400)
    if len(new_pw) < 8:
        return JSONResponse({"error": "新密码长度至少为 8 位"}, status_code=400)

    ip = _client_ip(request)
    async with runtime.sessions.ip_lock(ip):
        wait_s = runtime.sessions.check_rate_limit(ip)
        if wait_s > 0:
            return JSONResponse({"error": f"尝试次数过多，请在 {wait_s} 秒后重试"}, status_code=429)
        async with runtime.sessions.pw_semaphore:
            ok_old = await asyncio.to_thread(verify_password, old_pw, cfg.admin_password_hash)
        if not ok_old:
            lock_s = runtime.sessions.record_failure(ip)
            msg = f"当前密码不正确（已触发临时锁定 {lock_s} 秒）" if lock_s else "当前密码不正确"
            return JSONResponse({"error": msg}, status_code=400)
        runtime.sessions.clear_failures(ip)

    cur_payload = runtime.sessions.verify(request.cookies.get(SESSION_COOKIE_NAME))
    remember = bool(cur_payload.get("r")) if cur_payload else True
    async with runtime.sessions.pw_semaphore:
        cfg.admin_password_hash = await asyncio.to_thread(hash_password, new_pw)
    # Also rotate admin_token if enabled and explicitly notify caller
    rotated_token = False
    if cfg.admin_token:
        cfg.admin_token = secrets.token_urlsafe(24)
        rotated_token = True
    runtime.sessions.revoke_all()
    resp = JSONResponse({"ok": True, "session_epoch": cfg.session_epoch, "admin_token_rotated": rotated_token})
    if cur_payload is not None:
        tok, max_age = runtime.sessions.create(remember=remember)
        _set_session_cookie(resp, request, tok, max_age=max_age)
    return resp


async def admin_status(request: Request) -> JSONResponse:
    if err := _require_admin(request):
        return err
    models = await runtime.get_models(allow_stale=True)
    resp = JSONResponse({
        "vibe_version": VIBE_VERSION, "user_agent": VIBE_USER_AGENT,
        "host": cfg.host, "port": cfg.port, "admin_path": ADMIN_PATH,
        "admin_username": cfg.admin_username,
        "session_epoch": cfg.session_epoch,
        "remember_ttl_days": max(1, round(int(cfg.remember_ttl_s or 30 * 86400) / 86400)),
        "started_at": runtime.started_at,
        "uptime_s": int(time.time() - runtime.started_at),
        "proxy_api_key_count": len(cfg.proxy_api_keys),
        "proxy_api_keys_masked": [_mask_proxy_key(k) for k in cfg.proxy_api_keys],
        "budget_guard_enabled": cfg.budget_guard_enabled,
        "budget_guard_auto_pause": cfg.budget_guard_auto_pause,
        "allow_payg_overage": cfg.allow_payg_overage,
        "routing_strategy": cfg.routing_strategy,
        "budget_poll_interval_s": cfg.budget_poll_interval_s,
        "model_catalog_ttl_s": cfg.model_catalog_ttl_s,
        "accounts": runtime.store.public_accounts(),
        "models": models, "logs": list(runtime.logs)[:100],
    })
    cur_payload = runtime.sessions.verify(request.cookies.get(SESSION_COOKIE_NAME))
    if runtime.sessions.needs_renewal(cur_payload):
        remember = bool(cur_payload.get("r")) if cur_payload else True
        tok, max_age = runtime.sessions.create(remember=remember)
        _set_session_cookie(resp, request, tok, max_age=max_age)
    return resp


async def admin_reveal_proxy_key(request: Request) -> JSONResponse:
    if err := _require_admin(request, check_csrf=True):
        return err
    idx = int(request.path_params["idx"])
    if idx < 0 or idx >= len(cfg.proxy_api_keys):
        return JSONResponse({"error": "Proxy API Key 不存在"}, status_code=404)
    return JSONResponse({"ok": True, "index": idx, "key": cfg.proxy_api_keys[idx]}, headers={"Cache-Control": "no-store"})


async def admin_patch_settings(request: Request) -> JSONResponse:
    if err := _require_admin(request, check_csrf=True):
        return err
    body, err_resp = await _read_small_json(request, max_bytes=MAX_ADMIN_BODY_BYTES)
    if err_resp or body is None:
        return err_resp or JSONResponse({"error": "Invalid JSON"}, status_code=400)

    changed = False
    if "budget_guard_enabled" in body:
        cfg.budget_guard_enabled = bool(body["budget_guard_enabled"])
        changed = True
    if "budget_guard_auto_pause" in body:
        cfg.budget_guard_auto_pause = bool(body["budget_guard_auto_pause"])
        changed = True
    if "allow_payg_overage" in body:
        cfg.allow_payg_overage = bool(body["allow_payg_overage"])
        changed = True
    if "routing_strategy" in body:
        rs = str(body["routing_strategy"] or "").strip()
        if rs not in ROUTING_STRATEGIES:
            return JSONResponse({"error": f"routing_strategy 须为 {', '.join(ROUTING_STRATEGIES)} 之一"}, status_code=400)
        cfg.routing_strategy = rs
        changed = True
    if "budget_poll_interval_s" in body:
        try:
            val = int(body["budget_poll_interval_s"])
            if not (30 <= val <= 3600):
                return JSONResponse({"error": "budget_poll_interval_s 须在 30–3600 秒之间"}, status_code=400)
            cfg.budget_poll_interval_s = val
            changed = True
        except (TypeError, ValueError):
            return JSONResponse({"error": "budget_poll_interval_s 须为整数"}, status_code=400)
    if "model_catalog_ttl_s" in body:
        try:
            val = int(body["model_catalog_ttl_s"])
            if not (60 <= val <= 86400):
                return JSONResponse({"error": "model_catalog_ttl_s 须在 60–86400 秒之间"}, status_code=400)
            cfg.model_catalog_ttl_s = val
            changed = True
        except (TypeError, ValueError):
            return JSONResponse({"error": "model_catalog_ttl_s 须为整数"}, status_code=400)

    if body.get("generate_proxy_key"):
        new_key = f"sk-vibe-{secrets.token_urlsafe(24)}"
        cfg.proxy_api_keys.append(new_key)
        changed = True
    elif isinstance(body.get("add_proxy_key"), str) and body["add_proxy_key"].strip():
        nk = body["add_proxy_key"].strip()
        if not _PROXY_KEY_RE.fullmatch(nk) or is_placeholder_secret(nk):
            return JSONResponse({"error": "Proxy Key 仅允许 12–128 位字母、数字及 . _ ~ : / + -，且不能包含占位符"}, status_code=400)
        if nk in cfg.proxy_api_keys:
            return JSONResponse({"error": "该 Proxy API Key 已存在"}, status_code=400)
        cfg.proxy_api_keys.append(nk)
        changed = True
    if "delete_proxy_key_index" in body and body["delete_proxy_key_index"] is not None:
        try:
            d_idx = int(body["delete_proxy_key_index"])
        except (TypeError, ValueError):
            return JSONResponse({"error": "delete_proxy_key_index 须为整数"}, status_code=400)
        if len(cfg.proxy_api_keys) <= 1:
            return JSONResponse({"error": "至少保留一个可用的 Proxy API Key"}, status_code=400)
        if 0 <= d_idx < len(cfg.proxy_api_keys):
            cfg.proxy_api_keys.pop(d_idx)
            changed = True
    elif isinstance(body.get("delete_proxy_key"), str) and body["delete_proxy_key"].strip():
        dk = body["delete_proxy_key"].strip()
        if len(cfg.proxy_api_keys) <= 1:
            return JSONResponse({"error": "至少保留一个可用的 Proxy API Key"}, status_code=400)
        if dk in cfg.proxy_api_keys:
            cfg.proxy_api_keys = [k for k in cfg.proxy_api_keys if k != dk]
            changed = True

    if changed:
        save_config(cfg)
    return JSONResponse({"ok": True, "proxy_api_keys_masked": [_mask_proxy_key(k) for k in cfg.proxy_api_keys]})


async def admin_clear_logs(request: Request) -> JSONResponse:
    if err := _require_admin(request, check_csrf=True):
        return err
    runtime.logs.clear()
    return JSONResponse({"ok": True})


async def admin_test_chat(request: Request) -> Response:
    if err := _require_admin(request, check_csrf=True):
        return err
    if not runtime.client:
        return JSONResponse({"error": "Proxy client not initialized"}, status_code=503)
    body, err_resp = await _read_small_json(request, max_bytes=MAX_ADMIN_BODY_BYTES)
    if err_resp or body is None:
        return err_resp or JSONResponse({"error": "Invalid JSON"}, status_code=400)

    default_model = runtime.models_cache[0]["id"] if runtime.models_cache else ""
    model = str(body.get("model") or default_model).strip()
    if not model:
        return JSONResponse({"error": "请先选择模型"}, status_code=400)
    prompt = (str(body.get("prompt") or "").strip() or "Reply with 'OK' and confirm your model name briefly.")[:2000]
    account_id = str(body.get("account_id") or "").strip()
    reasoning_effort = str(body.get("reasoning_effort") or "").strip()
    want_stream = bool(body.get("stream", False))
    try:
        max_tokens = min(max(int(body.get("max_tokens") or 128), 16), 1024)
    except (TypeError, ValueError):
        max_tokens = 128

    req_payload: dict[str, Any] = {
        "model": model,
        "max_tokens": max_tokens,
        "messages": [{"role": "user", "content": prompt}],
    }
    if reasoning_effort:
        req_payload["reasoning_effort"] = reasoning_effort

    try:
        upstream_body, vibe_headers, session_id = prepare_vibe_request(
            req_payload, {}, model_aliases=runtime.model_aliases,
        )
    except Exception as exc:
        return JSONResponse({"error": f"Invalid request payload: {exc}"}, status_code=400)
    if account_id:
        acc = runtime.store.accounts.get(account_id)
        if not acc:
            return JSONResponse({"error": "指定账号不存在"}, status_code=404)
    else:
        cands = runtime.store.candidate_accounts(session_id=session_id, advance_rr=False)
        if not cands:
            return JSONResponse({"error": "暂无可用账号"}, status_code=503)
        acc = cands[0]

    acc_id, acc_label = acc["id"], acc.get("label", acc["id"])
    req_model = upstream_body.get("model", model)
    url = f"{cfg.api_base.rstrip('/')}/chat/completions"
    t0 = time.monotonic()

    async def _send_with_oidc_retry() -> httpx2.Response:
        assert runtime.client is not None
        auth_headers = await runtime.store.auth_headers_for(acc, runtime.client)
        req_obj = runtime.client.build_request("POST", url, headers={**vibe_headers, **auth_headers}, json=upstream_body)
        runtime.store.mark_proxied_traffic(acc_id)
        r = await runtime.client.send(req_obj, stream=True)
        if r.status_code == 401 and acc.get("type") == "oidc":
            try:
                await r.aread()
            finally:
                await r.aclose()
            if await runtime.store.ensure_oidc_fresh(acc, runtime.client, force=True):
                auth_headers = await runtime.store.auth_headers_for(acc, runtime.client)
                req_obj = runtime.client.build_request("POST", url, headers={**vibe_headers, **auth_headers}, json=upstream_body)
                r = await runtime.client.send(req_obj, stream=True)
            else:
                raise OidcRefreshFailedError("OIDC re-authentication required")
        return r

    if want_stream:
        def _sse_ev(event: str, payload: dict[str, Any]) -> bytes:
            return f"event: {event}\ndata: {json.dumps(payload, ensure_ascii=False)}\n\n".encode("utf-8")

        async def test_sse_gen() -> AsyncIterator[bytes]:
            resp: httpx2.Response | None = None
            ttft_ms: int | None = None
            last_usage: dict[str, Any] | None = None
            final_model = req_model
            saw_data = False
            stream_err = ""
            cancelled = False
            status_code = 200
            try:
                yield _sse_ev("meta", {"account": acc_label, "model": req_model})
                resp = await _send_with_oidc_retry()
                status_code = resp.status_code
                if resp.status_code != 200:
                    err_bytes = await resp.aread()
                    lat = int((time.monotonic() - t0) * 1000)
                    err_text = err_bytes.decode("utf-8", errors="replace")[:500]
                    stream_err = err_text
                    yield _sse_ev("error", {"ok": False, "status": resp.status_code, "model": req_model, "account": acc_label, "latency_ms": lat, "error": err_text})
                    return

                async for line in resp.aiter_lines():
                    if not line or not line.startswith("data:"):
                        continue
                    s = line[5:].strip()
                    if s == "[DONE]":
                        break
                    saw_data = True
                    try:
                        chunk = json.loads(s)
                    except Exception:
                        continue
                    if not isinstance(chunk, dict):
                        continue
                    if isinstance(chunk.get("error"), dict):
                        stream_err = chunk["error"].get("message") or json.dumps(chunk["error"], ensure_ascii=False)
                        status_code = 502
                        lat = int((time.monotonic() - t0) * 1000)
                        yield _sse_ev("error", {"ok": False, "status": 502, "model": final_model, "account": acc_label, "latency_ms": lat, "error": stream_err})
                        return
                    if isinstance(chunk.get("model"), str) and chunk["model"]:
                        final_model = chunk["model"]
                    if isinstance(chunk.get("usage"), dict):
                        last_usage = chunk["usage"]
                    norm = normalize_upstream_sse_chunk(chunk)
                    ch0 = (norm.get("choices") or [{}])[0] if isinstance(norm, dict) else {}
                    delta = ch0.get("delta") if isinstance(ch0, dict) else {}
                    if isinstance(delta, dict):
                        c_txt = delta.get("content") or ""
                        r_txt = delta.get("reasoning_content") or ""
                        if (c_txt or r_txt) and ttft_ms is None:
                            ttft_ms = int((time.monotonic() - t0) * 1000)
                        if c_txt or r_txt:
                            yield _sse_ev("delta", {"content": c_txt, "reasoning_content": r_txt, "ttft_ms": ttft_ms})
                lat = int((time.monotonic() - t0) * 1000)
                if not saw_data:
                    stream_err = "Empty upstream stream"
                    status_code = 502
                    yield _sse_ev("error", {"ok": False, "status": 502, "model": final_model, "account": acc_label, "latency_ms": lat, "error": stream_err})
                    return
                yield _sse_ev("done", {
                    "ok": True, "status": 200, "model": final_model, "account": acc_label,
                    "latency_ms": lat, "ttft_ms": ttft_ms, "usage": last_usage or {},
                })
            except (asyncio.CancelledError, GeneratorExit):
                cancelled = True
                raise
            except OidcRefreshFailedError as exc:
                stream_err = str(exc)
                status_code = 401
                lat = int((time.monotonic() - t0) * 1000)
                yield _sse_ev("error", {"ok": False, "status": 401, "model": final_model, "account": acc_label, "latency_ms": lat, "error": stream_err})
            except Exception as exc:
                stream_err = str(exc)
                status_code = 502
                lat = int((time.monotonic() - t0) * 1000)
                yield _sse_ev("error", {"ok": False, "status": 502, "model": final_model, "account": acc_label, "latency_ms": lat, "error": stream_err})
            finally:
                if resp is not None:
                    with anyio.CancelScope(shield=True):
                        try:
                            await resp.aclose()
                        except Exception:
                            pass
                lat = int((time.monotonic() - t0) * 1000)
                if not cancelled and status_code == 200 and saw_data and not stream_err:
                    runtime.store.record_success(acc_id)
                    runtime.add_log(model=final_model, account=acc_label, stream=True, status=200, latency_ms=lat, ttft_ms=ttft_ms, session_id=session_id, usage=last_usage)
                    runtime.schedule_post_budget_check(acc_id)
                elif cancelled:
                    runtime.add_log(model=final_model, account=acc_label, stream=True, status=499, latency_ms=lat, ttft_ms=ttft_ms, session_id=session_id, usage=last_usage, error="Test cancelled")
                    if saw_data:
                        runtime.schedule_post_budget_check(acc_id)
                else:
                    runtime.add_log(model=final_model, account=acc_label, stream=True, status=status_code if status_code != 200 else 502, latency_ms=lat, ttft_ms=ttft_ms, session_id=session_id, usage=last_usage, error=stream_err or "Upstream error")
                    if saw_data:
                        runtime.schedule_post_budget_check(acc_id)

        return SafeStreamingResponse(
            test_sse_gen(), status_code=200, media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )

    resp: httpx2.Response | None = None
    try:
        resp = await _send_with_oidc_retry()
        if resp.status_code != 200:
            try:
                err_bytes = await resp.aread()
            finally:
                await resp.aclose()
            lat = int((time.monotonic() - t0) * 1000)
            err_text = err_bytes.decode("utf-8", errors="replace")[:500]
            runtime.add_log(model=req_model, account=acc_label, stream=False, status=resp.status_code, latency_ms=lat, session_id=session_id, error=err_text)
            return JSONResponse({"ok": False, "status": resp.status_code, "model": req_model, "account": acc_label, "latency_ms": lat, "error": err_text})

        agg = SSECompletionAggregator(fallback_model=req_model)
        ttft_ms: int | None = None
        try:
            async for line in resp.aiter_lines():
                if not line or not line.startswith("data:"):
                    continue
                s = line[5:].strip()
                if s == "[DONE]":
                    break
                try:
                    raw_c = json.loads(s)
                except Exception:
                    continue
                norm_c = agg.feed(raw_c)
                if ttft_ms is None and isinstance(norm_c, dict) and _chunk_has_output(norm_c):
                    ttft_ms = int((time.monotonic() - t0) * 1000)
        finally:
            with anyio.CancelScope(shield=True):
                try:
                    await resp.aclose()
                except Exception:
                    pass
        lat = int((time.monotonic() - t0) * 1000)
        data = agg.finalize()
        msg = (data.get("choices") or [{}])[0].get("message", {})
        runtime.store.record_success(acc_id)
        runtime.add_log(model=req_model, account=acc_label, stream=False, status=200, latency_ms=lat, ttft_ms=ttft_ms, session_id=session_id, usage=data.get("usage"))
        runtime.schedule_post_budget_check(acc_id)
        return JSONResponse({
            "ok": True,
            "status": 200,
            "model": data.get("model", req_model),
            "account": acc_label,
            "latency_ms": lat,
            "ttft_ms": ttft_ms,
            "content": msg.get("content") or "",
            "reasoning_content": msg.get("reasoning_content") or "",
            "usage": data.get("usage") or {},
        })
    except OidcRefreshFailedError as exc:
        lat = int((time.monotonic() - t0) * 1000)
        runtime.add_log(model=req_model, account=acc_label, stream=False, status=401, latency_ms=lat, session_id=session_id, error=str(exc))
        return JSONResponse({"ok": False, "status": 401, "model": req_model, "account": acc_label, "latency_ms": lat, "error": str(exc)})
    except Exception as exc:
        if resp is not None:
            try:
                await resp.aclose()
            except Exception:
                pass
        lat = int((time.monotonic() - t0) * 1000)
        return JSONResponse({"ok": False, "status": 502, "model": req_model, "account": acc_label, "latency_ms": lat, "error": str(exc)})


async def admin_refresh_accounts(request: Request) -> JSONResponse:
    if err := _require_admin(request, check_csrf=True):
        return err
    if runtime.client:
        await runtime.store.refresh_all_accounts(runtime.client)
        await runtime.get_models(force=True)
    return JSONResponse({"ok": True, "accounts": runtime.store.public_accounts()})


async def admin_refresh_single_account(request: Request) -> JSONResponse:
    if err := _require_admin(request, check_csrf=True):
        return err
    acc_id = request.path_params["acc_id"]
    if acc_id not in runtime.store.accounts:
        return JSONResponse({"error": "Account not found"}, status_code=404)
    if runtime.client:
        await runtime.store.refresh_account_status(acc_id, runtime.client)
    return JSONResponse({"ok": True, "id": acc_id})


async def admin_patch_account(request: Request) -> JSONResponse:
    if err := _require_admin(request, check_csrf=True):
        return err
    patch, err_resp = await _read_small_json(request, max_bytes=MAX_ADMIN_BODY_BYTES)
    if err_resp or patch is None:
        return err_resp or JSONResponse({"error": "Invalid JSON"}, status_code=400)
    if "priority" in patch:
        try:
            patch["priority"] = int(patch["priority"])
        except (TypeError, ValueError):
            return JSONResponse({"error": "priority must be an integer"}, status_code=400)
    updated = runtime.store.update_account(request.path_params["acc_id"], patch)
    return JSONResponse({"ok": True}) if updated else JSONResponse({"error": "Account not found"}, status_code=404)


async def admin_delete_account(request: Request) -> JSONResponse:
    if err := _require_admin(request, check_csrf=True):
        return err
    acc_id = request.path_params["acc_id"]
    ok = await runtime.store.delete_account_async(acc_id)
    if ok:
        runtime._last_post_budget_check.pop(acc_id, None)
    return JSONResponse({"ok": True}) if ok else JSONResponse({"error": "Account not found"}, status_code=404)


async def admin_add_key(request: Request) -> JSONResponse:
    if err := _require_admin(request, check_csrf=True):
        return err
    body, err_resp = await _read_small_json(request, max_bytes=MAX_ADMIN_BODY_BYTES)
    if err_resp or body is None:
        return err_resp or JSONResponse({"error": "Invalid JSON"}, status_code=400)
    key = str(body.get("api_key", "")).strip()
    if not key:
        return JSONResponse({"error": "api_key is required"}, status_code=400)
    prio = None
    if "priority" in body and body["priority"] is not None:
        try:
            prio = int(body["priority"])
        except (TypeError, ValueError):
            return JSONResponse({"error": "priority must be an integer"}, status_code=400)
    acc = await runtime.store.add_manual_key_async(key, label=str(body.get("label", "")).strip(), priority=prio)
    if runtime.client:
        await runtime.store.refresh_account_status(acc["id"], runtime.client)
        if not runtime.models_cache:
            runtime.trigger_models_refresh_bg()
    return JSONResponse({"ok": True, "id": acc["id"]})


async def _read_optional_label(request: Request) -> tuple[str | None, JSONResponse | None]:
    cl = request.headers.get("content-length", "").strip()
    if cl.isdigit() and int(cl) > MAX_ADMIN_BODY_BYTES:
        return None, JSONResponse({"error": "请求体过大"}, status_code=413)
    buf = bytearray()
    async for chunk in request.stream():
        if not chunk:
            continue
        buf.extend(chunk)
        if len(buf) > MAX_ADMIN_BODY_BYTES:
            return None, JSONResponse({"error": "请求体过大"}, status_code=413)
    if not buf:
        return "", None
    try:
        body = json.loads(buf)
    except Exception:
        return None, JSONResponse({"error": "Invalid JSON"}, status_code=400)
    if not isinstance(body, dict):
        return None, JSONResponse({"error": "Body must be a JSON object"}, status_code=400)
    return str(body.get("label", "")).strip(), None


async def admin_oauth_vibe_start(request: Request) -> JSONResponse:
    if err := _require_admin(request, check_csrf=True):
        return err
    label, err_resp = await _read_optional_label(request)
    if err_resp:
        return err_resp
    try:
        return JSONResponse((await runtime.store.start_vibe_pkce_login(label=label or "")).to_public())
    except ValueError as exc:
        return JSONResponse({"error": str(exc)}, status_code=429)
    except Exception as exc:
        logger.warning("Failed to start Vibe OAuth: %s", exc)
        return JSONResponse({"error": str(exc)}, status_code=500)


async def admin_oauth_oidc_start(request: Request) -> JSONResponse:
    if err := _require_admin(request, check_csrf=True):
        return err
    label, err_resp = await _read_optional_label(request)
    if err_resp:
        return err_resp
    try:
        return JSONResponse((await runtime.store.start_oidc_device_login(label=label or "")).to_public())
    except ValueError as exc:
        return JSONResponse({"error": str(exc)}, status_code=429)
    except Exception as exc:
        logger.warning("Failed to start OIDC OAuth: %s", exc)
        return JSONResponse({"error": str(exc)}, status_code=500)


async def admin_oauth_session_status(request: Request) -> JSONResponse:
    if err := _require_admin(request):
        return err
    sess = runtime.store.oauth_sessions.get(request.path_params["session_id"])
    return JSONResponse(sess.to_public()) if sess else JSONResponse({"error": "Session not found"}, status_code=404)


routes = [
    Route("/health", health, methods=["GET"]),
    Route("/v1/models", list_models, methods=["GET"]),
    Route("/v1/chat/completions", chat_completions, methods=["POST"]),
    Route(f"{ADMIN_PATH}", admin_page, methods=["GET"]),
    Route(f"{ADMIN_PATH}/", admin_page, methods=["GET"]),
    Route(f"{ADMIN_PATH}/api/login", admin_login, methods=["POST"]),
    Route(f"{ADMIN_PATH}/api/logout", admin_logout, methods=["POST"]),
    Route(f"{ADMIN_PATH}/api/sessions/revoke-all", admin_revoke_all_sessions, methods=["POST"]),
    Route(f"{ADMIN_PATH}/api/password", admin_change_password, methods=["POST"]),
    Route(f"{ADMIN_PATH}/api/status", admin_status, methods=["GET"]),
    Route(f"{ADMIN_PATH}/api/proxy-keys/{{idx:int}}/reveal", admin_reveal_proxy_key, methods=["POST"]),
    Route(f"{ADMIN_PATH}/api/settings", admin_patch_settings, methods=["PATCH"]),
    Route(f"{ADMIN_PATH}/api/test-chat", admin_test_chat, methods=["POST"]),
    Route(f"{ADMIN_PATH}/api/logs", admin_clear_logs, methods=["DELETE"]),
    Route(f"{ADMIN_PATH}/api/accounts/refresh", admin_refresh_accounts, methods=["POST"]),
    Route(f"{ADMIN_PATH}/api/accounts/key", admin_add_key, methods=["POST"]),
    Route(f"{ADMIN_PATH}/api/accounts/{{acc_id:str}}/refresh", admin_refresh_single_account, methods=["POST"]),
    Route(f"{ADMIN_PATH}/api/accounts/{{acc_id:str}}", admin_patch_account, methods=["PATCH"]),
    Route(f"{ADMIN_PATH}/api/accounts/{{acc_id:str}}", admin_delete_account, methods=["DELETE"]),
    Route(f"{ADMIN_PATH}/api/oauth/vibe/start", admin_oauth_vibe_start, methods=["POST"]),
    Route(f"{ADMIN_PATH}/api/oauth/oidc/start", admin_oauth_oidc_start, methods=["POST"]),
    Route(f"{ADMIN_PATH}/api/oauth/sessions/{{session_id:str}}", admin_oauth_session_status, methods=["GET"]),
]

app = Starlette(routes=routes, lifespan=lifespan)
app.add_middleware(ScopedCORSMiddleware)

if __name__ == "__main__":
    uvicorn.run(app, host=cfg.host, port=cfg.port, log_level="info", proxy_headers=False)
