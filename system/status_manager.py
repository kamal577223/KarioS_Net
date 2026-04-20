from datetime import datetime
from typing import Any


def determine_overall_status(metrics: dict[str, Any], alerts: list[dict[str, Any]] | None = None, errors: list[str] | None = None) -> dict[str, str]:
    errors = errors or []
    alerts = alerts or []
    active_threats = int(metrics.get("active_threats", 0))
    anomaly_score = float(metrics.get("anomaly_score", 0.0))
    critical_alerts = sum(1 for alert in alerts if str(alert.get("severity", "")).upper() in ["HIGH", "CRITICAL"])
    recent_errors = len(errors)

    if recent_errors > 0 or critical_alerts > 0 or active_threats > 0 or anomaly_score > 0.2:
        return {"state": "UNDER ATTACK", "message": "Active threats detected or system anomalies identified."}

    last_checked = datetime.utcnow().isoformat() + "Z"
    return {"state": "SECURE", "message": f"System healthy as of {last_checked}."}
