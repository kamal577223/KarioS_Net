import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

from utils.config_loader import load_config


def ensure_log_path(log_path: Path) -> None:
    if not log_path.exists():
        log_path.mkdir(parents=True, exist_ok=True)


def get_logger(name: str, file_key: str) -> logging.Logger:
    config = load_config()
    log_root = Path(config.get("logging", {}).get("path", "logs"))
    ensure_log_path(log_root)
    file_name = config.get("logging", {}).get("files", {}).get(file_key, f"{file_key}.log")
    log_file = log_root / file_name

    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    level_name = config.get("logging", {}).get("level", "INFO")
    level = getattr(logging, level_name.upper(), logging.INFO)
    logger.setLevel(level)

    formatter = logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s", datefmt="%Y-%m-%d %H:%M:%S")

    handler = RotatingFileHandler(log_file, maxBytes=int(config.get("logging", {}).get("max_bytes", 5_242_880)), backupCount=int(config.get("logging", {}).get("backup_count", 5)), encoding="utf-8")
    handler.setFormatter(formatter)
    logger.addHandler(handler)

    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    logger.addHandler(stream_handler)

    logger.propagate = False
    return logger
