from datetime import datetime
from typing import Any

from license.license_manager import load_license
from utils.config_loader import get_config_value


def validate_license() -> dict[str, Any]:
    license_data = load_license()
    if not license_data:
        return {"valid": False, "reason": "License file missing."}

    key = str(license_data.get("license_key", ""))
    if not key.startswith(get_config_value("license.expected_prefix", "GHST-2026-")):
        return {"valid": False, "reason": "Invalid license key format."}

    expires_on = license_data.get("expires_on")
    if not expires_on:
        return {"valid": False, "reason": "Expiration date required."}

    try:
        expiry = datetime.fromisoformat(expires_on.replace("Z", "+00:00"))
    except ValueError:
        return {"valid": False, "reason": "Malformed expiration date."}

    now = datetime.utcnow()
    if now > expiry:
        return {"valid": False, "reason": "License expired."}

    return {"valid": True, "license_key": key, "expires_on": expires_on}
