import json
import os
import time
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
TRAFFIC_LOG = ROOT / 'network' / 'traffic_log.json'
DATABASE_NETWORK_LOG = ROOT / 'database' / 'logs' / 'network.json'
ALERTS_LOG = ROOT / 'database' / 'logs' / 'alerts.json'
ALERTS_FALLBACK = ROOT / 'database' / 'alerts.json'
DECEPTION_LOG = ROOT / 'database' / 'deception_events.json'
COWRIE_LOG = ROOT / 'deception' / 'cowrie' / 'logs' / 'cowrie.json'
COMMANDS_LOG = ROOT / 'database' / 'logs' / 'commands.json'
GEO_CACHE_FILE = ROOT / 'database' / 'logs' / 'geo_cache.json'
GHOST_TEMPLATE_DIR = ROOT / 'deception' / 'ghost_templates'
BACKEND_ENGINE_PATH = ROOT / 'backend' / 'main_engine.py'
MODEL_PATH = ROOT / 'backend' / 'models' / 'isolation_forest_v1.pkl'

SYSTEM_BOOT_TS = time.time()


def _tail_lines(path: Path, max_lines: int = 200, block_size: int = 8192) -> list[str]:
    if not path.exists() or path.stat().st_size == 0:
        return []

    lines: list[str] = []
    with path.open('rb') as f:
        f.seek(0, os.SEEK_END)
        file_size = f.tell()
        buffer = b''
        cursor = file_size

        while cursor > 0 and len(lines) <= max_lines:
            step = min(block_size, cursor)
            cursor -= step
            f.seek(cursor)
            buffer = f.read(step) + buffer
            lines = buffer.splitlines()

    decoded = [line.decode('utf-8', errors='ignore') for line in lines[-max_lines:]]
    return [line for line in decoded if line.strip()]


def _read_jsonl(path: Path, max_lines: int = 200) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for line in _tail_lines(path, max_lines=max_lines):
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return records


def _read_json_object(path: Path, max_lines: int = 200) -> list[dict[str, Any]]:
    if not path.exists():
        return []

    try:
        payload = json.loads(path.read_text(encoding='utf-8'))
        if isinstance(payload, dict):
            if isinstance(payload.get('alerts'), list):
                return payload['alerts'][-max_lines:]
            if isinstance(payload.get('commands'), list):
                return payload['commands'][-max_lines:]
        if isinstance(payload, list):
            return payload[-max_lines:]
    except json.JSONDecodeError:
        return _read_jsonl(path, max_lines=max_lines)
    except OSError:
        return []

    return []


def _safe_dt(ts: Any) -> datetime:
    try:
        return datetime.fromtimestamp(float(ts))
    except Exception:
        return datetime.fromtimestamp(time.time())


def load_traffic(limit: int = 500) -> pd.DataFrame:
    source = TRAFFIC_LOG if TRAFFIC_LOG.exists() else DATABASE_NETWORK_LOG
    records = _read_jsonl(source, max_lines=limit) if source.exists() else []
    if not records:
        return pd.DataFrame(columns=['timestamp', 'src', 'dst', 'proto', 'size', 'src_port', 'dst_port'])

    df = pd.DataFrame(records)
    expected = ['timestamp', 'src', 'dst', 'proto', 'size', 'src_port', 'dst_port']
    for col in expected:
        if col not in df.columns:
            df[col] = None

    df['timestamp'] = pd.to_numeric(df['timestamp'], errors='coerce').fillna(time.time())
    df['size'] = pd.to_numeric(df['size'], errors='coerce').fillna(0)
    df['dst_port'] = pd.to_numeric(df['dst_port'], errors='coerce').fillna(0)
    df['proto_label'] = df['proto'].map({6: 'TCP', 17: 'UDP', 1: 'ICMP'}).fillna('OTHER')
    df['time'] = df['timestamp'].apply(_safe_dt)
    return df.sort_values('timestamp', ascending=False)


def load_alerts(limit: int = 400) -> pd.DataFrame:
    source = ALERTS_LOG if ALERTS_LOG.exists() else ALERTS_FALLBACK
    records = _read_json_object(source, max_lines=limit) if source.exists() else []
    if not records:
        return pd.DataFrame(columns=['timestamp', 'attacker_ip', 'status', 'severity', 'attack_type', 'confidence'])

    df = pd.DataFrame(records)
    if 'attacker_ip' not in df.columns:
        df['attacker_ip'] = df.get('ip', 'unknown')
    if 'status' not in df.columns:
        df['status'] = 'DETECTION'

    if 'severity' not in df.columns:
        df['severity'] = 'High'
    if 'attack_type' not in df.columns:
        df['attack_type'] = 'Anomalous Traffic'
    if 'confidence' not in df.columns:
        df['confidence'] = 0.85

    df['timestamp'] = pd.to_numeric(df['timestamp'], errors='coerce').fillna(time.time())
    df['confidence'] = pd.to_numeric(df['confidence'], errors='coerce').fillna(0.85).clip(0, 1)
    df['time'] = df['timestamp'].apply(_safe_dt)
    return df.sort_values('timestamp', ascending=False)


def load_deception_events(limit: int = 300) -> pd.DataFrame:
    records = _read_jsonl(DECEPTION_LOG, max_lines=limit)
    if not records:
        return pd.DataFrame(columns=['timestamp', 'event', 'container_id', 'target_ip', 'decoy_type', 'status'])

    df = pd.DataFrame(records)
    for col in ['timestamp', 'event', 'container_id', 'target_ip', 'decoy_type', 'status']:
        if col not in df.columns:
            df[col] = None
    df['timestamp'] = pd.to_numeric(df['timestamp'], errors='coerce').fillna(time.time())
    df['time'] = df['timestamp'].apply(_safe_dt)
    return df.sort_values('timestamp', ascending=False)


def load_command_logs(limit: int = 200) -> pd.DataFrame:
    records = _read_json_object(COMMANDS_LOG, max_lines=limit) if COMMANDS_LOG.exists() else []
    if not records:
        return pd.DataFrame(columns=['timestamp', 'src_ip', 'command', 'event'])

    df = pd.DataFrame(records)
    expected = ['timestamp', 'src_ip', 'command', 'event']
    for col in expected:
        if col not in df.columns:
            df[col] = None
    df['timestamp'] = pd.to_numeric(df['timestamp'], errors='coerce').fillna(time.time())
    df['time'] = df['timestamp'].apply(_safe_dt)
    return df.sort_values('timestamp', ascending=False)


def _resolve_geolocation(ip: str, cache: dict[str, dict]) -> dict[str, object]:
    if not ip or ip == 'unknown':
        return {}
    if ip in cache:
        return cache[ip]

    try:
        from utils.geolocation import get_location
        geo = get_location(ip)
    except Exception:
        geo = {}

    if geo:
        geo['ip'] = ip
        cache[ip] = geo
        try:
            GEO_CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
            GEO_CACHE_FILE.write_text(json.dumps(cache, indent=2), encoding='utf-8')
        except Exception:
            pass
    return geo


def load_cowrie_logs(limit: int = 200) -> pd.DataFrame:
    records = _read_jsonl(COWRIE_LOG, max_lines=limit)
    if not records:
        return pd.DataFrame(columns=['timestamp', 'src_ip', 'username', 'password', 'command', 'severity'])

    df = pd.DataFrame(records)
    expected = ['timestamp', 'src_ip', 'username', 'password', 'command', 'severity']
    for col in expected:
        if col not in df.columns:
            df[col] = None

    df['severity'] = df['severity'].fillna('High')
    df['timestamp'] = pd.to_numeric(df['timestamp'], errors='coerce').fillna(time.time())
    df['time'] = df['timestamp'].apply(_safe_dt)
    return df.sort_values('timestamp', ascending=False)


def get_ghost_template_count() -> int:
    if not GHOST_TEMPLATE_DIR.exists():
        return 0
    return len([p for p in GHOST_TEMPLATE_DIR.iterdir() if p.is_file()])


def get_uptime() -> str:
    elapsed = int(max(0, time.time() - SYSTEM_BOOT_TS))
    h = elapsed // 3600
    m = (elapsed % 3600) // 60
    s = elapsed % 60
    return f'{h:02d}:{m:02d}:{s:02d}'


def _compute_anomaly_status(traffic_df: pd.DataFrame) -> dict[str, Any]:
    status = {
        'model_status': 'Unavailable',
        'anomaly_score': 0.0,
        'last_prediction': 'N/A',
        'detection_count': 0,
    }

    if traffic_df.empty or not MODEL_PATH.exists():
        return status

    try:
        import joblib  # type: ignore

        features = traffic_df[['size', 'proto', 'dst_port']].copy()
        features = features.rename(columns={'proto': 'proto_numeric'})
        features['proto_numeric'] = pd.to_numeric(features['proto_numeric'], errors='coerce').fillna(0)

        model = joblib.load(MODEL_PATH)
        predictions = model.predict(features)
        status['model_status'] = 'Running'
        status['last_prediction'] = 'Anomaly' if predictions[0] == -1 else 'Normal'
        status['detection_count'] = int((predictions == -1).sum())
        status['anomaly_score'] = float(status['detection_count']) / max(len(predictions), 1)
    except Exception:
        return status

    return status


def _compute_average_detection_time(alerts_df: pd.DataFrame) -> float:
    if alerts_df.empty or len(alerts_df) < 2:
        return 0.0

    ordered = alerts_df.sort_values('timestamp')
    deltas = ordered['timestamp'].diff().dropna()
    if deltas.empty:
        return 0.0
    return float(max(0.0, deltas.mean()))


def _risk_score(active_threats: int, anomaly_score: float, total_alerts: int) -> int:
    raw = (active_threats * 12) + (anomaly_score * 100 * 0.6) + min(total_alerts, 100) * 0.2
    return int(min(100, round(raw)))


def get_mongo_stats() -> dict[str, Any]:
    try:
        from database import mongo_client  # type: ignore

        traffic_count = mongo_client.traffic_col.count_documents({})
        alerts_count = mongo_client.alerts_col.count_documents({})
        return {
            'connected': True,
            'traffic_docs': int(traffic_count),
            'alert_docs': int(alerts_count),
        }
    except Exception:
        return {
            'connected': False,
            'traffic_docs': 0,
            'alert_docs': 0,
        }


def build_live_snapshot() -> dict[str, Any]:
    traffic_df = load_traffic(limit=1200)
    alerts_df = load_alerts(limit=600)
    deception_df = load_deception_events(limit=300)
    cowrie_df = load_cowrie_logs(limit=300)
    ml_status = _compute_anomaly_status(traffic_df.head(300))

    now = time.time()
    recent_alerts_df = alerts_df[alerts_df['timestamp'] >= now - 120] if not alerts_df.empty else alerts_df
    active_threats = int(len(recent_alerts_df))

    top_ips = []
    if not alerts_df.empty:
        counts = Counter(alerts_df['attacker_ip'].astype(str).tolist())
        top_ips = counts.most_common(5)

    most_freq_attack = 'N/A'
    if not alerts_df.empty:
        most_freq_attack = str(alerts_df['attack_type'].value_counts().idxmax())

    cowrie_top_attacker = 'N/A'
    if not cowrie_df.empty:
        cowrie_top_attacker = str(cowrie_df['src_ip'].value_counts().idxmax())

    commands_df = load_command_logs(limit=300)
    blocked_ips = 0
    if not alerts_df.empty:
        blocked_ips = int(alerts_df[alerts_df['severity'].astype(str).str.lower() == 'high']['attacker_ip'].nunique())

    geo_cache = {}
    if GEO_CACHE_FILE.exists():
        try:
            geo_cache = json.loads(GEO_CACHE_FILE.read_text(encoding='utf-8'))
        except Exception:
            geo_cache = {}

    geo_points = []
    for ip, _ in top_ips:
        geo = _resolve_geolocation(str(ip), geo_cache)
        if geo and geo.get('lat') is not None and geo.get('lon') is not None:
            geo_points.append(geo)

    metrics = {
        'total_alerts': int(len(alerts_df)),
        'active_threats': active_threats,
        'packets_captured': int(len(traffic_df)),
        'ghost_nodes_active': int(len(deception_df[deception_df['status'].astype(str).str.upper().isin(['TRAPPING', 'ACTIVE'])])),
        'system_uptime': get_uptime(),
        'templates': get_ghost_template_count(),
        'interaction_sessions': int(len(deception_df)),
        'cowrie_total_attacks': int(len(cowrie_df)),
        'cowrie_top_attacker': cowrie_top_attacker,
        'cowrie_command_count': int(cowrie_df['command'].dropna().shape[0]) if not cowrie_df.empty else 0,
        'blocked_ips': blocked_ips,
        'commands_captured': int(len(commands_df)) if not commands_df.empty else 0,
        'threat_score': int(_risk_score(active_threats, ml_status['anomaly_score'], int(len(alerts_df)))),
    }

    insights = {
        'top_attacking_ips': top_ips,
        'most_frequent_attack': most_freq_attack,
        'average_detection_time': _compute_average_detection_time(alerts_df),
        'risk_score': _risk_score(metrics['active_threats'], ml_status['anomaly_score'], metrics['total_alerts']),
        'geo_points': geo_points,
    }

    connections = {
        'traffic_log': TRAFFIC_LOG.exists() or DATABASE_NETWORK_LOG.exists(),
        'alerts_log': ALERTS_LOG.exists() or ALERTS_FALLBACK.exists(),
        'cowrie_log': COWRIE_LOG.exists(),
        'mongo': get_mongo_stats()['connected'],
        'backend_engine': BACKEND_ENGINE_PATH.exists(),
        'deception_templates': GHOST_TEMPLATE_DIR.exists(),
    }

    return {
        'traffic': traffic_df,
        'alerts': alerts_df,
        'deception': deception_df,
        'cowrie': cowrie_df,
        'ml': ml_status,
        'metrics': metrics,
        'insights': insights,
        'connections': connections,
    }
