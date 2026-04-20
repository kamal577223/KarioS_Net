from datetime import datetime
from typing import Any

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from auth.login import authenticate_user
from auth.logout import logout_token
from utils.logging_config import get_logger

logger = get_logger("auth_routes", "system")
router = APIRouter()


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    expires_at: int
    username: str
    role: str


@router.post("/login", response_model=TokenResponse)
def login(request: LoginRequest) -> Any:
    auth_result = authenticate_user(request.username, request.password)
    if not auth_result:
        logger.warning("Failed login attempt for user %s", request.username)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials or account is locked.")

    logger.info("User %s authenticated successfully", request.username)
    return auth_result


class LogoutResponse(BaseModel):
    success: bool
    message: str


@router.post("/logout", response_model=LogoutResponse)
def logout(token: str) -> Any:
    if not logout_token(token):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token.")
    logger.info("Token logout completed.")
    return {"success": True, "message": "Logout successful."}
