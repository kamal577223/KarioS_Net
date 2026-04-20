from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException, status

from api.dependencies import require_permission
from deception.deploy_ghost import VortexDeceptionEngine
from utils.logging_config import get_logger

logger = get_logger("deception_routes", "system")
router = APIRouter()


def _load_engine() -> VortexDeceptionEngine | None:
    try:
        return VortexDeceptionEngine()
    except Exception as exc:
        logger.error("Failed to initialize deception engine: %s", exc)
        return None


class DeployRequest(BaseModel):
    target_ip: str
    service_type: str = "ssh"


class DeployResponse(BaseModel):
    success: bool
    message: str
    container: str | None = None


@router.post("/deploy-ghost", dependencies=[Depends(require_permission("deploy"))], response_model=DeployResponse)
def deploy_ghost(request: DeployRequest) -> DeployResponse:
    engine = _load_engine()
    if not engine:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Deception engine unavailable.")

    try:
        engine.trigger_ghost_service(attacker_ip=request.target_ip, service_type=request.service_type)
        logger.info("Ghost deploy request accepted for %s", request.target_ip)
        return DeployResponse(success=True, message="Ghost deployment initiated.", container=None)
    except Exception as exc:
        logger.error("Ghost deploy failed: %s", exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to deploy ghost node.")
