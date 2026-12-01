from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
import secrets
import tempfile
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent
CONFIG_FILE = BASE_DIR / "config.json"
AUTH_DIR = BASE_DIR / "auths"
DEFAULT_VIBE_ENV = Path.home() / ".vibe" / ".env"

PBKDF2_ITERS = 260_000
ROUTING_STRATEGIES = ("sticky_priority", "most_vibe_budget", "round_robin")
_ADMIN_PATH_RE = re.compile(r"^/[A-Za-z0-9/_-]{1,64}$")
_PLACEHOLDER_MARKERS = ("REPLACE_WITH", "CHANGEME", "YOUR_KEY_HERE")


def is_placeholder_secret(val: str) -> bool:
    up = (val or "").upper()
    return any(m in up for m in _PLACEHOLDER_MARKERS)


def atomic_write_json(path: Path, data: Any) -> None:
    """Atomically write JSON with 0o600 permissions from creation (no TOCTOU window)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    fd, tmp_name = tempfile.mkstemp(dir=str(path.parent), prefix=f".{path.stem}.", suffix=".tmp")
    tmp_path = Path(tmp_name)
    fd_owned = True
    try:
        try:
            os.chmod(fd, 0o600)
        except (OSError, NotImplementedError):
            pass
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            fd_owned = False
            f.write(payload)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, path)
        try:
            os.chmod(path, 0o600)
        except (OSError, NotImplementedError):
            pass
    except Exception:
        if fd_owned:
            try:
                os.close(fd)
            except OSError:
                pass
        tmp_path.unlink(missing_ok=True)
        raise


def hash_password(password: str, salt: str | None = None) -> str:
    salt_hex = salt or secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), PBKDF2_ITERS)
    return f"pbkdf2_sha256${PBKDF2_ITERS}${salt_hex}${dk.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        scheme, iters_s, salt_hex, expected_hex = stored.split("$", 3)
        if scheme != "pbkdf2_sha256":
            return False
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), int(iters_s))
        return hmac.compare_digest(dk.hex().encode("utf-8"), expected_hex.encode("utf-8"))
    except Exception:
        return False


def normalize_admin_path(raw: str) -> str:
    p = "/" + (raw or "/vibe-panel").strip().strip("/")
    p = re.sub(r"/+", "/", p)
    if (
        p in ("/", "/health")
        or p == "/v1"
        or p.startswith("/v1/")
        or not _ADMIN_PATH_RE.match(p)
    ):
        return "/vibe-panel"
    return p


@dataclass
class ProxyConfig:
    host: str = "127.0.0.1"
    port: int = 8318
    proxy_api_keys: list[str] = field(default_factory=list)
    trusted_proxies: list[str] = field(default_factory=lambda: ["127.0.0.1", "::1"])
    trust_cf_header: bool = False
    admin_path: str = "/vibe-panel"
    admin_username: str = "admin"
    admin_password_hash: str = ""
    admin_token: str = ""
    session_secret: str = ""
    session_epoch: int = 1
    session_ttl_s: int = 12 * 3600
    remember_ttl_s: int = 30 * 86400
    auto_import_vibe_env: bool = False
    max_request_body_mb: int = 16
    api_base: str = "https://api.mistral.ai/v1"
    console_base: str = "https://console.mistral.ai"
    oidc_issuer: str = "https://auth.mistral.ai"
    oidc_client_id: str = "829da7e7-628f-4795-829a-8cca609c76d4"
    oidc_audience: str = "https://api.mistral.ai"
    budget_guard_enabled: bool = True
    budget_guard_auto_pause: bool = True
    allow_payg_overage: bool = False
    routing_strategy: str = "sticky_priority"
    budget_poll_interval_s: int = 180
    model_catalog_ttl_s: int = 600
    request_timeout_s: float = 300.0
    max_log_entries: int = 200


def load_or_init_config() -> ProxyConfig:
    AUTH_DIR.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(AUTH_DIR, 0o700)
    except OSError:
        pass

    if CONFIG_FILE.exists():
        raw = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        cfg = ProxyConfig(**{k: v for k, v in raw.items() if k in ProxyConfig.__dataclass_fields__})
        changed = False
        norm_path = normalize_admin_path(cfg.admin_path)
        if cfg.admin_path != norm_path:
            cfg.admin_path = norm_path
            changed = True

        # Strip/replace any placeholder secrets from copied example configs
        raw_keys = cfg.proxy_api_keys if isinstance(cfg.proxy_api_keys, list) else []
        cleaned_keys = [k.strip() for k in raw_keys if isinstance(k, str) and k.strip() and not is_placeholder_secret(k)]
        if cleaned_keys != cfg.proxy_api_keys:
            cfg.proxy_api_keys = cleaned_keys
            changed = True
        if not cfg.proxy_api_keys:
            cfg.proxy_api_keys = [f"sk-vibe-{secrets.token_urlsafe(24)}"]
            changed = True

        if cfg.admin_token and is_placeholder_secret(cfg.admin_token):
            cfg.admin_token = ""
            changed = True

        if not cfg.session_secret or is_placeholder_secret(cfg.session_secret):
            cfg.session_secret = secrets.token_hex(32)
            changed = True
        try:
            ep = int(cfg.session_epoch)
        except (TypeError, ValueError):
            ep = 1
        if ep < 1:
            ep = 1
        if cfg.session_epoch != ep:
            cfg.session_epoch = ep
            changed = True
        if cfg.routing_strategy not in ROUTING_STRATEGIES:
            cfg.routing_strategy = "sticky_priority"
            changed = True
        if not cfg.admin_username:
            cfg.admin_username = "admin"
            changed = True
        if not cfg.admin_password_hash:
            init_pw = secrets.token_urlsafe(12)
            cfg.admin_password_hash = hash_password(init_pw)
            changed = True
            print(f"[INIT] Generated initial admin password for '{cfg.admin_username}': {init_pw}", flush=True)
        if changed:
            save_config(cfg)
        return cfg

    init_pw = secrets.token_urlsafe(12)
    cfg = ProxyConfig(
        proxy_api_keys=[f"sk-vibe-{secrets.token_urlsafe(24)}"],
        admin_path="/vibe-panel",
        admin_username="admin",
        admin_password_hash=hash_password(init_pw),
        admin_token="",
        session_secret=secrets.token_hex(32),
    )
    save_config(cfg)
    print(f"[INIT] Generated initial admin password for '{cfg.admin_username}': {init_pw}", flush=True)
    return cfg


def save_config(cfg: ProxyConfig) -> None:
    atomic_write_json(CONFIG_FILE, asdict(cfg))
