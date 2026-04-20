import json
from pathlib import Path

LOG_FILE = Path(__file__).resolve().parents[1] / "cowrie" / "logs" / "cowrie.json"
COMMANDS_LOG = Path(__file__).resolve().parents[2] / "database" / "logs" / "commands.json"


def extract_commands():
    commands = []
    if not LOG_FILE.exists():
        return commands

    with LOG_FILE.open("r", encoding="utf-8") as f:
        for line in f:
            try:
                data = json.loads(line)
                if "command" in data and data["command"]:
                    commands.append(
                        {
                            "timestamp": data.get("timestamp", ""),
                            "src_ip": data.get("src_ip", data.get("src", "unknown")),
                            "command": data["command"],
                            "event": data.get("event", "command")
                        }
                    )
            except json.JSONDecodeError:
                continue
    return commands


def save_commands():
    commands = extract_commands()
    COMMANDS_LOG.parent.mkdir(parents=True, exist_ok=True)
    COMMANDS_LOG.write_text(json.dumps({"commands": commands}, indent=2), encoding="utf-8")


if __name__ == "__main__":
    save_commands()
    print(f"Saved {len(extract_commands())} commands to {COMMANDS_LOG}")
