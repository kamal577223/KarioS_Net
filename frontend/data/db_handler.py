import pandas as pd
import json
import os
import pymongo

MONGO_URI = "mongodb://localhost:27017/"
DB_NAME = "ghostnet_vortex"

def get_db_connection():
    try:
        client = pymongo.MongoClient(MONGO_URI, serverSelectionTimeoutMS=1000)
        # Check if server is available
        client.admin.command('ping')
        return client[DB_NAME]
    except:
        return None

def fetch_traffic_data(limit=20):
    db = get_db_connection()
    if db is not None:
        try:
            data = list(db.network_profiles.find().sort("timestamp", -1).limit(limit))
            if data:
                df = pd.DataFrame(data)
                return df.drop(columns=['_id'], errors='ignore')
        except:
            pass
            
    # REAL-TIME FALLBACK: Read the raw sniffer log
    path = "network/traffic_log.json"
    if os.path.exists(path):
        with open(path, "r") as f:
            lines = f.readlines()
            if not lines: return pd.DataFrame()
            # Get the very latest lines
            last_lines = lines[-limit:]
            raw = [json.loads(l) for l in last_lines]
            df = pd.DataFrame(raw)
            # Ensure columns exist for the UI
            for col in ['src', 'dst', 'proto', 'size']:
                if col not in df.columns: df[col] = "..."
            return df
    return pd.DataFrame()

def fetch_threat_alerts():
    path = "database/alerts.json"
    if os.path.exists(path):
        with open(path, "r") as f:
            lines = f.readlines()
            return [json.loads(l) for l in lines[-10:]] # Return last 10 alerts
    return []