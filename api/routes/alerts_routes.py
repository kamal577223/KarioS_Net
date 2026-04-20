import json
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, Query

from api.dependencies import require_permission
from utils.logging_config import get_logger

logger = get_logger("alerts_routes", "system")
router = APIRouter()
ROOT = Path(__file__).resolve().parents[2]
ALERTS_LOG = ROOT / "logs" / "alerts.log"


def _read_alerts(limit: int = 200) -> list[dict[str, Any]]:
    if not ALERTS_LOG.exists():
        return []

    records: list[dict[str, Any]] = []
    with ALERTS_LOG.open("r", encoding="utf-8") as f:
        for line in f.readlines()[-limit:]:
            try:
                records.append(json.loads(line.strip()))
            except json.JSONDecodeError:
                continue
    return records


@router.get("/alerts", dependencies=[Depends(require_permission("read"))])
def get_alerts(limit: int = Query(200, ge=1, le=1000)) -> dict[str, Any]:
    logger.info("Serving alerts feed to API client.")
    alerts = _read_alerts(limit=limit)
    return {"count": len(alerts), "alerts": alerts}
