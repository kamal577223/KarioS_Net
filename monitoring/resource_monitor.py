import psutil


def cpu_usage() -> float:
    return psutil.cpu_percent(interval=0.5)


def memory_usage() -> float:
    return psutil.virtual_memory().percent


def disk_usage(path: str = "/") -> float:
    return psutil.disk_usage(path).percent


def network_activity() -> dict[str, float]:
    stats = psutil.net_io_counters()
    return {
        "bytes_sent": float(stats.bytes_sent),
        "bytes_recv": float(stats.bytes_recv),
        "packets_sent": float(stats.packets_sent),
        "packets_recv": float(stats.packets_recv),
    }
