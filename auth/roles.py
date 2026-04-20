from typing import Iterable

PERMISSIONS = {
    "Admin": [
        "read",
        "write",
        "deploy",
        "system_settings",
        "user_management",
    ],
    "Analyst": [
        "read",
        "deploy",
        "audit",
    ],
    "Viewer": [
        "read",
    ],
}


def has_permission(role: str, action: str) -> bool:
    return action in PERMISSIONS.get(role, [])


def allowed_actions(role: str) -> list[str]:
    return PERMISSIONS.get(role, [])
