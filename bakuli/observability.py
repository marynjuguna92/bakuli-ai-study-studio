"""Process-local request performance counters."""
from collections import defaultdict
from threading import Lock

_lock = Lock()
_counts = defaultdict(lambda: {"requests": 0, "errors": 0, "total_ms": 0.0, "max_ms": 0.0})


def record(route: str, status: int, elapsed_ms: float):
    with _lock:
        item = _counts[route]
        item["requests"] += 1
        item["errors"] += int(status >= 500)
        item["total_ms"] += elapsed_ms
        item["max_ms"] = max(item["max_ms"], elapsed_ms)


def snapshot():
    with _lock:
        return {route: {"requests": item["requests"], "server_errors": item["errors"],
                        "mean_ms": round(item["total_ms"] / item["requests"], 2),
                        "max_ms": round(item["max_ms"], 2)}
                for route, item in _counts.items()}
