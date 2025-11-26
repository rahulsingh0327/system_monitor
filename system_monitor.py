from server import mcp
import datetime
import psutil
from typing import Any, Dict, List


def sys_cpu_memory() -> Dict[str, Any]:
    """
    Return a snapshot of CPU and memory usage.

    Returns:
        Dict with cpu_percent, cpu_count, mem_total, mem_used, mem_percent.
    """
    mem = psutil.virtual_memory()
    return {
        "cpu_percent": psutil.cpu_percent(interval=0.5),
        "cpu_count": psutil.cpu_count(logical=True),
        "mem_total": mem.total,
        "mem_used": mem.used,
        "mem_percent": mem.percent
    }


def sys_disk() -> Dict[str, Any]:
    """
    Return disk usage for the root filesystem.

    Returns:
        Dict with total, used, free, percent.
    """
    d = psutil.disk_usage("/")
    return {"total": d.total, "used": d.used, "free": d.free, "percent": d.percent}


def sys_processes(limit: int = 10) -> List[Dict[str, Any]]:
    """
    Return top `limit` processes by memory usage.

    Args:
        limit: Maximum number of processes to return.

    Returns:
        List of dicts with pid, name, mem_rss, cpu_percent.
    """
    procs = []
    for p in psutil.process_iter(["pid", "name", "memory_info", "cpu_percent"]):
        try:
            mi = p.info.get("memory_info")
            procs.append({"pid": p.info.get("pid"), "name": p.info.get("name"), "mem_rss": getattr(mi, "rss", None), "cpu": p.info.get("cpu_percent")})
        except Exception:
            continue
    procs = sorted([p for p in procs if p["mem_rss"] is not None], key=lambda x: x["mem_rss"], reverse=True)
    return procs[:limit]


@mcp.tool()
def system_monitor(action: str = "summary", top_n: int = 10) -> Dict[str, Any]:
    """
    System monitoring tool with actions:
        - summary: CPU + memory + disk snapshot
        - processes: top N processes by memory usage

    Args:
        action: 'summary' or 'processes'
        top_n: Number of processes for 'processes' action

    Returns:
        Dict with monitoring data.

    Notes:
        Requires psutil.
    """
    action = action.lower()
    if action == "summary":
        out = sys_cpu_memory()
        out["disk"] = sys_disk()
        out["timestamp"] = datetime.datetime.utcnow().isoformat() + "Z"
        return out
    if action == "processes":
        return {"processes": sys_processes(limit=top_n)}
    raise ValueError("Unsupported action. Use 'summary' or 'processes'.")
