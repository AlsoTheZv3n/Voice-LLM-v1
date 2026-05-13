"""Netzwerk-Diagnose Tool (ping, dns, port_check).

Phase 4.4: network_diagnose(action, target, port) -> dict.
"""

import platform
import socket
import subprocess


def network_diagnose(action: str, target: str, port: int | None = None) -> dict:
    if action == "ping":
        flag = "-n" if platform.system() == "Windows" else "-c"
        try:
            result = subprocess.run(
                ["ping", flag, "4", target],
                capture_output=True,
                text=True,
                timeout=15,
                encoding="utf-8",
                errors="replace",
            )
            return {
                "target": target,
                "reachable": result.returncode == 0,
                "output": (result.stdout or "")[:500],
            }
        except subprocess.TimeoutExpired:
            return {"target": target, "reachable": False, "error": "Timeout"}
        except Exception as e:
            return {"target": target, "reachable": False, "error": str(e)}

    if action == "dns":
        try:
            ip = socket.gethostbyname(target)
            return {"hostname": target, "ip": ip, "resolved": True}
        except socket.gaierror as e:
            return {"hostname": target, "resolved": False, "error": str(e)}

    if action == "port_check":
        if port is None:
            return {"error": "Port ist erforderlich fuer port_check", "target": target}
        try:
            with socket.create_connection((target, port), timeout=3):
                return {"target": target, "port": port, "open": True}
        except (TimeoutError, OSError):
            return {"target": target, "port": port, "open": False}

    return {"error": f"Unbekannte Aktion: {action}"}
