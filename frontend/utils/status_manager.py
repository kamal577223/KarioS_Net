from typing import Any


def determine_system_status(snapshot: dict[str, Any]) -> dict[str, str]:
    connections = snapshot.get("connections", {})
    alerts_df = snapshot.get("alerts")
    ml_status = snapshot.get("ml", {})
    metrics = snapshot.get("metrics", {})

    if not all(bool(v) for v in connections.values()):
        return {"label": "WARNING", "color": "#f59e0b", "icon": "⚠️"}

    active_threats = int(metrics.get("active_threats", 0))
    anomaly_score = float(ml_status.get("anomaly_score", 0.0))
    threat_score = int(metrics.get("threat_score", 0))

    if active_threats > 0 or anomaly_score > 0.2 or threat_score > 60 or (alerts_df is not None and not alerts_df.empty):
        return {"label": "UNDER ATTACK", "color": "#ef4444", "icon": "🔥"}

    return {"label": "SECURE", "color": "#22c55e", "icon": "✅"}
