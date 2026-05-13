"""Dienste verwalten (start, stop, restart, status).

Phase 4.5: manage_service(service_name, action) -> dict.
- Windows: PowerShell (Start-Service / Stop-Service / Restart-Service / Get-Service)
- Linux: systemctl
"""

import platform
import subprocess


def manage_service(service_name: str, action: str) -> dict:
    if action not in ("start", "stop", "restart", "status"):
        return {
            "service": service_name,
            "action": action,
            "error": f"Unbekannte Aktion: {action}",
        }

    if platform.system() == "Windows":
        ps_commands = {
            "start": f"Start-Service -Name '{service_name}'",
            "stop": f"Stop-Service -Name '{service_name}'",
            "restart": f"Restart-Service -Name '{service_name}'",
            "status": (
                f"Get-Service -Name '{service_name}' "
                "| Select-Object Name, Status, DisplayName | ConvertTo-Json"
            ),
        }
        cmd = ["powershell", "-NoProfile", "-NonInteractive", "-Command", ps_commands[action]]
    else:
        cmd = ["systemctl", action, service_name]

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=15,
            encoding="utf-8",
            errors="replace",
        )
        return {
            "service": service_name,
            "action": action,
            "success": result.returncode == 0,
            "output": (result.stdout or "").strip()[:500],
            "error": (result.stderr or "").strip()[:200] if result.returncode != 0 else None,
        }
    except subprocess.TimeoutExpired:
        return {"service": service_name, "action": action, "error": "Timeout"}
    except Exception as e:
        return {"service": service_name, "action": action, "error": str(e)}
