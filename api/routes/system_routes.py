from fastapi import APIRouter, Depends

from api.dependencies import require_permission
from database.mongo_client import traffic_col, alerts_col
from monitoring.resource_monitor import cpu_usage, disk_usage, memory_usage, network_activity
from monitoring.service_monitor import check_services
from system.status_manager import determine_overall_status
from utils.logging_config import get_logger

logger = get_logger("system_routes", "system")
router = APIRouter()


def _load_recent_alerts(limit: int = 50) -> list[dict[str, str]]:
    try:
        records = list(alerts_col.find({}, sort=[("timestamp", -1)], limit=limit))
        for record in records:
            record.pop("_id", None)
        return records
    except Exception:
        return []


def _build_metrics() -> dict[str, int]:
    try:
        return {
            "traffic_documents": int(traffic_col.count_documents({})),
            "alert_documents": int(alerts_col.count_documents({})),
        }
    except Exception:
        return {"traffic_documents": 0, "alert_documents": 0}


@router.get("/system-status", dependencies=[Depends(require_permission("read"))])
def get_system_status() -> dict[str, str]:
    metrics = {"active_threats": 0, "anomaly_score": 0.0}
    state = determine_overall_status(metrics, _load_recent_alerts())
    logger.info("Delivering system status: %s", state)
    return state


@router.get("/health", dependencies=[Depends(require_permission("read"))])
def get_health() -> dict[str, object]:
    health = {
        "cpu_percent": cpu_usage(),
        "memory_percent": memory_usage(),
        "disk_percent": disk_usage("/"),
        "network": network_activity(),
        "services": check_services(),
    }
    logger.debug("Health payload: %s", health)
    return health


@router.get("/metrics", dependencies=[Depends(require_permission("read"))])
def get_metrics() -> dict[str, object]:
    payload = {
        "database_stats": _build_metrics(),
        "recent_alerts": len(_load_recent_alerts(20)),
        "last_polled": True,
    }
    logger.info("API metrics request served.")
    return payload
