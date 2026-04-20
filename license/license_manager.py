import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
STORE_FILE = ROOT / "license_store.json"


def load_license() -> dict[str, Any]:
    if not STORE_FILE.exists():
        return {}
    try:
        with STORE_FILE.open("r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        return {}


def save_license(license_data: dict[str, Any]) -> None:
    STORE_FILE.parent.mkdir(parents=True, exist_ok=True)
    with STORE_FILE.open("w", encoding="utf-8") as f:
        json.dump(license_data, f, indent=2)
