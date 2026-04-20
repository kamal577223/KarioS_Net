from datetime import datetime
from typing import Any


def determine_status(metrics: dict[str, Any], active_alerts: int = 0, recent_errors: int = 0) -> dict[str, str]:
    if recent_errors > 0:
        return {"state": "OFFLINE", "message": "System issues detected, check error logs."}

    if active_alerts > 0 or metrics.get("active_threats", 0) > 0 or metrics.get("anomaly_score", 0) > 0.2:
        return {"state": "UNDER ATTACK", "message": "High threat activity detected."}

    if metrics.get("cpu_percent", 0) >= 85 or metrics.get("memory_percent", 0) >= 90:
        return {"state": "WARNING", "message": "Resource pressure is high."}

    return {"state": "SECURE", "message": f"System secure as of {datetime.utcnow().isoformat()}Z."}
