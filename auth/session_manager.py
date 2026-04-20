import json
import time
import uuid
from pathlib import Path
from typing import Any

from utils.config_loader import get_config_value

ROOT = Path(__file__).resolve().parents[1]
SESSION_STORE = ROOT / "sessions.json"
LOCKOUT_STORE = ROOT / "lockouts.json"


def _read_store(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        return {}


def _write_store(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def create_session(username: str, role: str) -> str:
    sessions = _read_store(SESSION_STORE)
    token_id = str(uuid.uuid4())
    expiry = int(time.time()) + int(get_config_value("security.session_timeout_minutes", 60)) * 60
    sessions[token_id] = {
        "username": username,
        "role": role,
        "created_at": int(time.time()),
        "expires_at": expiry,
        "active": True,
    }
    _write_store(SESSION_STORE, sessions)
    return token_id


def revoke_session(token_id: str) -> None:
    sessions = _read_store(SESSION_STORE)
    if token_id in sessions:
        sessions[token_id]["active"] = False
        sessions[token_id]["revoked_at"] = int(time.time())
        _write_store(SESSION_STORE, sessions)


def validate_session(token_id: str) -> dict[str, Any] | None:
    sessions = _read_store(SESSION_STORE)
    session = sessions.get(token_id)
    if not session or not session.get("active", False):
        return None
    if int(time.time()) > int(session.get("expires_at", 0)):
        session["active"] = False
        _write_store(SESSION_STORE, sessions)
        return None
    return session


def record_failed_attempt(username: str) -> None:
    lockouts = _read_store(LOCKOUT_STORE)
    entry = lockouts.get(username, {"attempts": 0, "last_attempt": 0, "locked_until": 0})
    entry["attempts"] = entry.get("attempts", 0) + 1
    entry["last_attempt"] = int(time.time())
    max_attempts = int(get_config_value("security.max_login_attempts", 5))
    lockout_seconds = int(get_config_value("security.lockout_minutes", 15)) * 60
    if entry["attempts"] >= max_attempts:
        entry["locked_until"] = int(time.time()) + lockout_seconds
    lockouts[username] = entry
    _write_store(LOCKOUT_STORE, lockouts)


def is_locked_out(username: str) -> bool:
    lockouts = _read_store(LOCKOUT_STORE)
    entry = lockouts.get(username, {})
    locked_until = int(entry.get("locked_until", 0))
    if int(time.time()) < locked_until:
        return True
    if entry.get("attempts", 0) >= int(get_config_value("security.max_login_attempts", 5)):
        entry["attempts"] = 0
        entry["locked_until"] = 0
        _write_store(LOCKOUT_STORE, lockouts)
    return False


def reset_attempts(username: str) -> None:
    lockouts = _read_store(LOCKOUT_STORE)
    if username in lockouts:
        lockouts[username] = {"attempts": 0, "last_attempt": 0, "locked_until": 0}
        _write_store(LOCKOUT_STORE, lockouts)
