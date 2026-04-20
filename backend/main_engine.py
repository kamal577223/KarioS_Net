import json
import time
from pathlib import Path
from typing import Any

from alerts.alert_manager import emit_alert
from backend.status_manager import determine_status
from backend.threat_scoring import calculate_score
from database.mongo_client import sync_all
from deception.deploy_ghost import VortexDeceptionEngine
from license.license_validator import validate_license
from models.anomaly_detector import train_or_load_model
from processors.feature_extractor import extract_features
from utils.config_loader import load_config
from utils.geolocation import get_location
from utils.logging_config import get_logger

logger = get_logger("backend_engine", "system")
ROOT = Path(__file__).resolve().parents[1]
TRAFFIC_LOG = ROOT.parent / "network" / "traffic_log.json"
ALERTS_LOG = ROOT.parent / "database" / "logs" / "alerts.json"


def _load_alert_file() -> dict[str, list[dict[str, object]]]:
    if not ALERTS_LOG.exists():
        return {"alerts": []}

    try:
        payload = json.loads(ALERTS_LOG.read_text(encoding="utf-8"))
        if isinstance(payload, dict) and isinstance(payload.get("alerts"), list):
            return payload
        if isinstance(payload, list):
            return {"alerts": payload}
    except json.JSONDecodeError:
        pass

    alerts: list[dict[str, object]] = []
    with ALERTS_LOG.open("r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            try:
                alerts.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return {"alerts": alerts}


def _populate_threat_data(alert: dict[str, object]) -> dict[str, object]:
    scored = calculate_score(alert)
    alert["threat_score"] = scored["threat_score"]
    alert["threat_level"] = scored["threat_level"]

    geo = get_location(str(alert.get("ip", alert.get("attacker_ip", ""))))
    if geo:
        alert["geo"] = geo
        alert["country"] = geo.get("country")
        alert["city"] = geo.get("city")
        alert["isp"] = geo.get("isp")
        alert["latitude"] = geo.get("lat")
        alert["longitude"] = geo.get("lon")

    return alert


def save_alert(alert: dict[str, object]) -> None:
    alert = _populate_threat_data(alert)
    data = _load_alert_file()
    data["alerts"].append(alert)
    ALERTS_LOG.parent.mkdir(parents=True, exist_ok=True)
    ALERTS_LOG.write_text(json.dumps(data, indent=2), encoding="utf-8")


def process_cowrie_log(log: dict[str, object]) -> None:
    alert = {
        "ip": log.get("src_ip"),
        "username": log.get("username"),
        "password": log.get("password"),
        "command": log.get("command"),
        "severity": "High",
        "timestamp": log.get("timestamp") or time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "source": "cowrie",
    }
    save_alert(alert)
    emit_alert("Cowrie Honeypot Attack", "HIGH", f"{alert['ip']} attempted {alert['command']}", alert)
    logger.info("Processed Cowrie log entry from %s", alert["ip"])


def write_alert(alert: dict[str, object]) -> None:
    try:
        save_alert(alert)
    except Exception as exc:
        logger.error("Failed to write alert record: %s", exc)


def run_engine() -> None:
    logger.info("Vortex Backend Engine started.")
    license_status = validate_license()
    if not license_status.get("valid", False):
        emit_alert("License Validation Failed", "CRITICAL", license_status.get("reason", "Unknown"), {})
        logger.error("License invalid: %s", license_status.get("reason"))
        return

    model = train_or_load_model()
    deception_engine = VortexDeceptionEngine()

    while True:
        try:
            if not TRAFFIC_LOG.exists() or TRAFFIC_LOG.stat().st_size == 0:
                logger.info("Waiting for network traffic log generation...")
                time.sleep(3)
                continue

            with TRAFFIC_LOG.open("r", encoding="utf-8") as f:
                raw_lines = f.readlines()[-20:]
                raw_packets = [json.loads(line) for line in raw_lines if line.strip()]

            if not raw_packets:
                time.sleep(2)
                continue

            features = extract_features(raw_packets)
            if model is None:
                if len(features) > 5:
                    logger.info("Training anomaly model on initial traffic payload.")
                    model = train_or_load_model(data=features)
                else:
                    logger.info("Collecting more traffic before model training.")
                    time.sleep(2)
                    continue

            predictions = model.predict(features)
            total_threats = 0
            for index, prediction in enumerate(predictions):
                if prediction == -1:
                    total_threats += 1
                    attacker_ip = raw_packets[index].get("src", "unknown")
                    alert_record = {
                        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                        "attacker_ip": attacker_ip,
                        "status": "DECEPTION_TRIGGERED",
                        "severity": "HIGH",
                        "attack_type": "Anomalous Traffic",
                        "confidence": 0.92,
                        "source": "network",
                    }
                    write_alert(alert_record)
                    emit_alert("Attack Detected", "HIGH", f"Anomaly detected from {attacker_ip}", alert_record)
                    if deception_engine:
                        deception_engine.trigger_ghost_service(attacker_ip=attacker_ip, service_type="ssh")

            status = determine_status({"active_threats": total_threats, "anomaly_score": float(total_threats) / max(len(predictions), 1)})
            logger.info("Engine status: %s", status["state"])

            sync_all()
            time.sleep(1)

        except Exception as exc:
            logger.error("Backend engine error: %s", exc)
            emit_alert("Engine Failure", "CRITICAL", str(exc), {})
            time.sleep(5)

if __name__ == "__main__":
    run_engine()