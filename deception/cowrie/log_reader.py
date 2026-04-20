import json
import time
from pathlib import Path

from backend.main_engine import process_cowrie_log
from deception.command_visualizer import save_commands

LOG_FILE = Path(__file__).resolve().parents[1] / "logs" / "cowrie.json"


def read_logs() -> list[dict[str, object]]:
    if not LOG_FILE.exists():
        return []

    with LOG_FILE.open("r", encoding="utf-8") as f:
        lines = f.readlines()

    data: list[dict[str, object]] = []
    for line in lines:
        try:
            entry = json.loads(line)
            data.append(entry)
        except json.JSONDecodeError:
            continue
    return data


def watch_logs() -> None:
    last_count = 0
    while True:
        logs = read_logs()
        if len(logs) > last_count:
            for log in logs[last_count:]:
                print("New attack detected")
                print(log)
                try:
                    process_cowrie_log(log)
                    save_commands()
                except Exception as exc:
                    print(f"Failed processing cowrie log: {exc}")
            last_count = len(logs)
        time.sleep(2)


if __name__ == "__main__":
    watch_logs()
