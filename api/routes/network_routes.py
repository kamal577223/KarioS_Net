import json
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, Query

from api.dependencies import require_permission
from utils.logging_config import get_logger

logger = get_logger("network_routes", "system")
router = APIRouter()
ROOT = Path(__file__).resolve().parents[2]
TRAFFIC_LOG = ROOT / "network" / "traffic_log.json"


def _read_traffic(limit: int = 200) -> list[dict[str, Any]]:
    if not TRAFFIC_LOG.exists():
        return []

    records: list[dict[str, Any]] = []
    with TRAFFIC_LOG.open("r", encoding="utf-8") as f:
        for line in f.readlines()[-limit:]:
            try:
                records.append(json.loads(line.strip()))
            except json.JSONDecodeError:
                continue
    return records


@router.get("/traffic", dependencies=[Depends(require_permission("read"))])
def get_traffic(limit: int = Query(200, ge=1, le=1000)) -> dict[str, Any]:
    logger.info("Serving traffic feed to API client.")
    traffic = _read_traffic(limit=limit)
    return {"count": len(traffic), "traffic": traffic}
