import json
import os
import time
from pathlib import Path

import pymongo
from pymongo.errors import ServerSelectionTimeoutError
from utils.config_loader import load_config
from utils.logging_config import get_logger

logger = get_logger("mongo_client", "system")
ROOT = Path(__file__).resolve().parents[1]
CONFIG = load_config()
MONGO_URI = os.environ.get("MONGO_URI", CONFIG.get("database", {}).get("uri", "mongodb://localhost:27017/"))
client = pymongo.MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)

try:
    db = client[CONFIG.get("database", {}).get("name", "ghostnet_vortex")]
except ServerSelectionTimeoutError:
    db = None
    logger.error("Unable to connect to MongoDB at %s", MONGO_URI)

traffic_col = db["network_profiles"] if db else None
alerts_col = db["threat_intelligence"] if db else None


def sync_logs_to_db(file_path: str, collection):
    if not os.path.exists(file_path) or collection is None:
        return

    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            try:
                data = json.loads(line.strip())
                if not collection.find_one(data):
                    collection.insert_one(data)
            except json.JSONDecodeError:
                continue
            except Exception as exc:
                logger.error("Failed to sync log line to DB: %s", exc)


def sync_all() -> None:
    sync_logs_to_db(str(ROOT.parent / "network" / "traffic_log.json"), traffic_col)
    sync_logs_to_db(str(ROOT.parent / "database" / "alerts.json"), alerts_col)


if __name__ == "__main__":
    logger.info("MongoDB sync engine started.")
    while True:
        try:
            sync_all()
        except Exception as exc:
            logger.error("MongoDB sync failed: %s", exc)
        time.sleep(10)
