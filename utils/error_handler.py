import traceback
from functools import wraps
from typing import Callable

from fastapi import Request
from fastapi.responses import JSONResponse

from utils.logging_config import get_logger

error_logger = get_logger("error_handler", "errors")


def handle_errors(func: Callable) -> Callable:
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as exc:
            error_message = f"Unhandled exception in {func.__name__}: {exc}"
            error_logger.error(error_message)
            error_logger.debug(traceback.format_exc())
            return {
                "error": "A system error occurred. Check logs for details.",
                "details": str(exc),
            }

    return wrapper


async def fastapi_exception_handler(request: Request, exc: Exception):
    error_logger.error("Unhandled API error: %s", exc)
    error_logger.debug(traceback.format_exc())
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error. Please contact an administrator."},
    )
