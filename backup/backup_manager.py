import json
import os
import shutil
import time
from datetime import datetime
from pathlib import Path

import pymongo
from utils.config_loader import load_config
from utils.logging_config import get_logger

logger = get_logger("backup_manager", "system")

ROOT = Path(__file__).resolve().parents[1]
BACKUP_ROOT = ROOT / "backup_store"


def _safe_write(path: Path, data: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def backup_logs_and_config() -> None:
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    archive_dir = BACKUP_ROOT / timestamp
    archive_dir.mkdir(parents=True, exist_ok=True)

    for source in [ROOT / "logs", ROOT / "config", ROOT / "auth", ROOT / "license"]:
        if source.exists():
            dest = archive_dir / source.name
            if source.is_dir():
                shutil.copytree(source, dest, dirs_exist_ok=True)
            else:
                shutil.copy2(source, dest)

    logger.info("Backup completed for logs, config, auth, and license files.")


def backup_database() -> None:
    config = load_config()
    uri = config.get("database", {}).get("uri", "mongodb://localhost:27017/")
    try:
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000)
        db = client.get_database()
        backup_dir = BACKUP_ROOT / "mongo_data"
        backup_dir.mkdir(parents=True, exist_ok=True)
        for name in db.list_collection_names():
            collection = db[name]
            data = list(collection.find({}))
            for record in data:
                record.pop("_id", None)
            _safe_write(backup_dir / f"{name}.json", data)
        logger.info("MongoDB backup completed with %s collections.", len(db.list_collection_names()))
    except Exception as exc:
        logger.error("Database backup failed: %s", exc)


def run_backup_loop() -> None:
    interval_seconds = int(load_config().get("monitoring", {}).get("backup_interval_hours", 24)) * 3600
    logger.info("Backup manager started, interval %s seconds.", interval_seconds)
    while True:
        try:
            backup_logs_and_config()
            backup_database()
        except Exception as exc:
            logger.error("Backup cycle failure: %s", exc)
        time.sleep(interval_seconds)


if __name__ == "__main__":
    run_backup_loop()
