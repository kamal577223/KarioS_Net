from typing import Any

from auth.login import decode_access_token
from auth.session_manager import revoke_session


def logout_token(token: str) -> bool:
    decoded = decode_access_token(token)
    if not decoded:
        return False

    jti = decoded.get("jti")
    if not jti:
        return False

    revoke_session(jti)
    return True
