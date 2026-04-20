import time
from datetime import datetime

from alerts.alert_manager import emit_alert
from monitoring.resource_monitor import cpu_usage, disk_usage, memory_usage, network_activity
from monitoring.service_monitor import check_services
from utils.config_loader import load_config
from utils.logging_config import get_logger

logger = get_logger("health_monitor", "system")


def monitor_loop() -> None:
    config = load_config().get("monitoring", {})
    interval = int(config.get("service_poll_seconds", 5))
    cpu_threshold = float(config.get("cpu_threshold", 85))
    memory_threshold = float(config.get("memory_threshold", 90))
    disk_threshold = float(config.get("disk_threshold", 90))

    logger.info("Starting health monitor service.")
    while True:
        try:
            metrics = {
                "cpu": cpu_usage(),
                "memory": memory_usage(),
                "disk": disk_usage("/"),
                "network": network_activity(),
                "services": check_services(),
                "timestamp": datetime.utcnow().isoformat() + "Z",
            }

            logger.info("Health snapshot: %s", metrics)

            if metrics["cpu"] >= cpu_threshold:
                emit_alert("High CPU Usage", "HIGH", f"CPU usage at {metrics['cpu']:.1f}%.", metrics)
            if metrics["memory"] >= memory_threshold:
                emit_alert("High Memory Usage", "HIGH", f"Memory usage at {metrics['memory']:.1f}%.", metrics)
            if metrics["disk"] >= disk_threshold:
                emit_alert("High Disk Usage", "HIGH", f"Disk usage at {metrics['disk']:.1f}%.", metrics)
            if not metrics["services"].get("database", True):
                emit_alert("Database Unreachable", "CRITICAL", "MongoDB service is unavailable.", metrics)
            if not metrics["services"].get("api", True):
                emit_alert("API Unreachable", "WARNING", "API service not reachable.", metrics)

            time.sleep(interval)
        except Exception as exc:
            logger.error("Health monitor loop failed: %s", exc)
            emit_alert("Health Monitor Failure", "CRITICAL", str(exc), {})
            time.sleep(interval)


if __name__ == "__main__":
    monitor_loop()
