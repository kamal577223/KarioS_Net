import socket
from typing import Any

import pymongo
from utils.config_loader import load_config


def _is_port_open(host: str, port: int) -> bool:
    try:
        with socket.create_connection((host, port), timeout=2):
            return True
    except OSError:
        return False


def database_available(uri: str) -> bool:
    try:
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=3000)
        client.server_info()
        return True
    except Exception:
        return False


def api_available(host: str, port: int) -> bool:
    return _is_port_open(host, port)


def check_services() -> dict[str, Any]:
    config = load_config()
    api_host = config.get("api", {}).get("host", "127.0.0.1")
    api_port = int(config.get("api", {}).get("port", 8000))
    mongo_uri = load_config().get("database", {}).get("uri", "mongodb://localhost:27017/")

    return {
        "api": api_available(api_host, api_port),
        "database": database_available(mongo_uri),
    }
