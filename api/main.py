from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from api.dependencies import get_current_user
from api.routes.auth_routes import router as auth_router
from api.routes.alerts_routes import router as alerts_router
from api.routes.deception_routes import router as deception_router
from api.routes.network_routes import router as network_router
from api.routes.system_routes import router as system_router
from auth.users import load_users
from license.license_validator import validate_license
from utils.config_loader import load_config
from utils.error_handler import fastapi_exception_handler
from utils.logging_config import get_logger

config = load_config()
logger = get_logger("api", "system")

app = FastAPI(
    title="GhostNet Vortex API",
    version="1.0.0",
    description="On-premise cybersecurity platform API for local authentication, alerts, traffic, deception orchestration, and health status.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501", "http://127.0.0.1:8501"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(alerts_router)
app.include_router(network_router)
app.include_router(deception_router)
app.include_router(system_router)


@app.on_event("startup")
def startup_event() -> None:
    load_users()
    license_status = validate_license()
    if not license_status.get("valid", False):
        logger.error("License validation failed during startup: %s", license_status.get("reason"))
    else:
        logger.info("License validated successfully. Expires on %s", license_status.get("expires_on"))


@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info("API request %s %s", request.method, request.url.path)
    response = await call_next(request)
    logger.info("Response status %s for %s", response.status_code, request.url.path)
    return response


@app.exception_handler(Exception)
async def catch_exceptions(request: Request, exc: Exception):
    return await fastapi_exception_handler(request, exc)


@app.get("/whoami")
def whoami(user: dict[str, str] = get_current_user()):
    return {"username": user.get("sub"), "role": user.get("role")}


@app.get("/healthcheck")
def healthcheck():
    return {"status": "OK", "service": "GhostNet Vortex API"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=config.get("api", {}).get("host", "0.0.0.0"), port=int(config.get("api", {}).get("port", 8000)), log_level="info")
