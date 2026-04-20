import time
from typing import Any

import jwt
from auth.session_manager import create_session, is_locked_out, record_failed_attempt, reset_attempts, validate_session
from auth.users import get_user, verify_password
from utils.config_loader import get_config_value


def _get_secret_key() -> str:
    return str(get_config_value("api.secret_key", "change_this_secret"))


def authenticate_user(username: str, password: str) -> dict[str, Any] | None:
    if is_locked_out(username):
        return None

    user = get_user(username)
    if not user or not verify_password(password, user.get("password", "")):
        record_failed_attempt(username)
        return None

    reset_attempts(username)
    token_id = create_session(username, user.get("role", "Viewer"))
    expiry = int(time.time()) + int(get_config_value("api.token_expiry_minutes", 30)) * 60
    payload = {
        "sub": username,
        "role": user.get("role", "Viewer"),
        "jti": token_id,
        "exp": expiry,
    }
    token = jwt.encode(payload, _get_secret_key(), algorithm="HS256")
    return {
        "access_token": token,
        "token_type": "bearer",
        "expires_at": expiry,
        "username": username,
        "role": user.get("role", "Viewer"),
    }


def decode_access_token(token: str) -> dict[str, Any] | None:
    try:
        decoded = jwt.decode(token, _get_secret_key(), algorithms=["HS256"])
        if validate_session(decoded.get("jti", "")) is None:
            return None
        return decoded
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None
