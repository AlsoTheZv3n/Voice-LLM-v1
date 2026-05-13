"""System-Info Tool (CPU, RAM, Disk, Prozesse).

Phase 4.2: get_system_info(category) -> dict. Cross-platform.
"""

import platform

import psutil


def get_system_info(category: str) -> dict:
    result: dict = {"os": platform.system(), "category": category}

    if category in ("cpu", "all"):
        freq = psutil.cpu_freq()
        result["cpu"] = {
            "percent": psutil.cpu_percent(interval=0.5),
            "cores_physical": psutil.cpu_count(logical=False),
            "cores_logical": psutil.cpu_count(logical=True),
            "freq_mhz": round(freq.current) if freq else None,
        }

    if category in ("ram", "all"):
        r = psutil.virtual_memory()
        result["ram"] = {
            "total_gb": round(r.total / 1e9, 1),
            "available_gb": round(r.available / 1e9, 1),
            "used_percent": r.percent,
        }

    if category in ("disk", "all"):
        path = "C:\\" if platform.system() == "Windows" else "/"
        d = psutil.disk_usage(path)
        result["disk"] = {
            "path": path,
            "total_gb": round(d.total / 1e9, 1),
            "free_gb": round(d.free / 1e9, 1),
            "used_percent": d.percent,
        }

    if category in ("processes", "all"):
        procs = []
        for p in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent"]):
            try:
                procs.append(p.info)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        result["processes"] = sorted(procs, key=lambda x: x.get("cpu_percent") or 0, reverse=True)[
            :10
        ]

    return result
