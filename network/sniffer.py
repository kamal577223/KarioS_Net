import json
import time
from pathlib import Path

from scapy.all import sniff, IP, TCP, UDP

TRAFFIC_LOG_PATH = Path("network") / "traffic_log.json"
DATABASE_NETWORK_LOG = Path("database") / "logs" / "network.json"


def _ensure_paths() -> None:
    TRAFFIC_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    DATABASE_NETWORK_LOG.parent.mkdir(parents=True, exist_ok=True)


def packet_callback(packet):
    if packet.haslayer(IP):
        packet_info = {
            "timestamp": time.time(),
            "src": packet[IP].src,
            "dst": packet[IP].dst,
            "proto": packet[IP].proto,
            "size": len(packet),
            "src_port": packet.sport if packet.haslayer(TCP) or packet.haslayer(UDP) else 0,
            "dst_port": packet.dport if packet.haslayer(TCP) or packet.haslayer(UDP) else 0,
        }

        _ensure_paths()
        try:
            with TRAFFIC_LOG_PATH.open("a", encoding="utf-8") as f:
                f.write(json.dumps(packet_info) + "\n")
            with DATABASE_NETWORK_LOG.open("a", encoding="utf-8") as dbf:
                dbf.write(json.dumps(packet_info) + "\n")
        except Exception as exc:
            print(f"Traffic write failure: {exc}")


def start_sniffing(interface=None):
    print(f"📡 GhostNet Sniffer Started on {interface if interface else 'default interface'}...")
    sniff(
        iface=interface,
        prn=packet_callback,
        store=False,
    )


if __name__ == "__main__":
    _ensure_paths()
    start_sniffing()