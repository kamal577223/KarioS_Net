import pandas as pd
import json

def get_recent_traffic(limit=100):
    """
    Reads the last N packets from the log for the UI or ML analysis.
    """
    packets = []
    try:
        with open("network/traffic_log.json", "r") as f:
            # Efficiently read the last lines of the file
            lines = f.readlines()
            for line in lines[-limit:]:
                packets.append(json.loads(line))
    except FileNotFoundError:
        return pd.DataFrame()
        
    return pd.DataFrame(packets)

def clear_logs():
    """Resets the traffic log to prevent file bloat."""
    open("network/traffic_log.json", "w").close()