# database/schema.py

# STEP 2: DEEP PACKET PROFILING SCHEMA
# Defines how we extract key connection data [cite: 47, 48]
TRAFFIC_SCHEMA = {
    "timestamp": float,    # Time of capture
    "src_ip": str,         # Attacker/Source IP [cite: 63]
    "dst_port": int,       # Target service port [cite: 93]
    "protocol": str,       # TCP/UDP/ICMP [cite: 48]
    "size": int,           # Packet size for ML analysis [cite: 62]
    "risk_score": float    # Score from ML-Powered Analysis [cite: 64]
}

# STEP 6: SECURE FORENSIC LOGGING SCHEMA
# Defines the metadata for captured attacker behavior [cite: 57, 58]
ALERT_SCHEMA = {
    "alert_id": str,       # Unique identifier for the threat
    "attacker_ip": str,    # Identified malicious source [cite: 48]
    "decoy_id": str,       # The ID of the spawned Ghost Service [cite: 55]
    "commands": list,      # Captured attacker behavior and commands [cite: 37]
    "status": str          # "CONTAINED" or "OBSERVING" [cite: 65]
}

def validate_data(data, schema):
    """
    Optional helper to ensure incoming JSON logs match 
    the system capabilities before database insertion[cite: 35].
    """
    for key, value_type in schema.items():
        if key in data and not isinstance(data[key], value_type):
            return False
    return True