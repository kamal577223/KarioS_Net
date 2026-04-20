import json
from pathlib import Path

import requests

CACHE_FILE = Path("database") / "logs" / "geo_cache.json"


def get_location(ip):
    if not ip:
        return {}

    CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
    cache = {}
    try:
        if CACHE_FILE.exists():
            cache = json.loads(CACHE_FILE.read_text(encoding="utf-8"))
    except Exception:
        cache = {}

    if ip in cache:
        return cache[ip]

    url = f"http://ip-api.com/json/{ip}"
    try:
        response = requests.get(url, timeout=5)
        data = response.json()
        geo = {
            "country": data.get("country"),
            "city": data.get("city"),
            "isp": data.get("isp"),
            "lat": data.get("lat"),
            "lon": data.get("lon"),
            "timezone": data.get("timezone"),
        }
        cache[ip] = geo
        try:
            CACHE_FILE.write_text(json.dumps(cache, indent=2), encoding="utf-8")
        except Exception:
            pass
        return geo
    except Exception:
        return {}
