from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from auth.login import decode_access_token
from auth.roles import has_permission
from utils.logging_config import get_logger

logger = get_logger("api_dependencies", "system")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")


def get_current_user(token: str = Depends(oauth2_scheme)) -> dict[str, str]:
    payload = decode_access_token(token)
    if not payload:
        logger.warning("Invalid or expired token attempt.")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authentication credentials.")
    return payload


def require_permission(action: str):
    def permission_dependency(user: dict[str, str] = Depends(get_current_user)) -> dict[str, str]:
        if not has_permission(user.get("role", "Viewer"), action):
            logger.warning("Access denied for %s on action %s.", user.get("sub"), action)
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions.")
        return user

    return permission_dependency
