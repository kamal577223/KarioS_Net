import json
from pathlib import Path
from typing import Any

import bcrypt

ROOT = Path(__file__).resolve().parents[1]
USER_STORE = ROOT / "users.json"


def _hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def _default_user_data() -> dict[str, Any]:
    return {
        "admin": {
            "username": "admin",
            "password": _hash_password("AdminPass2026!"),
            "role": "Admin",
        },
        "analyst": {
            "username": "analyst",
            "password": _hash_password("AnalystPass2026!"),
            "role": "Analyst",
        },
        "viewer": {
            "username": "viewer",
            "password": _hash_password("ViewerPass2026!"),
            "role": "Viewer",
        },
    }


def _ensure_user_store() -> None:
    if not USER_STORE.exists():
        USER_STORE.parent.mkdir(parents=True, exist_ok=True)
        with USER_STORE.open("w", encoding="utf-8") as f:
            json.dump(_default_user_data(), f, indent=2)


def load_users() -> dict[str, Any]:
    _ensure_user_store()
    with USER_STORE.open("r", encoding="utf-8") as f:
        return json.load(f)


def get_user(username: str) -> dict[str, Any] | None:
    users = load_users()
    return users.get(username)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))
    except ValueError:
        return False


def add_user(username: str, password: str, role: str) -> bool:
    users = load_users()
    if username in users:
        return False
    users[username] = {
        "username": username,
        "password": _hash_password(password),
        "role": role,
    }
    with USER_STORE.open("w", encoding="utf-8") as f:
        json.dump(users, f, indent=2)
    return True
