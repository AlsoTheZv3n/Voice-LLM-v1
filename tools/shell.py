"""Shell-Befehle ausfuehren (mit Whitelist).

Phase 4.3: run_shell(command, timeout) -> dict.
- ALLOWED_PREFIXES Sicherheits-Whitelist (Praefix-basiert)
- PowerShell auf Windows, bash auf Linux
- Output begrenzt (stdout max 2000, stderr max 500 Zeichen)
"""

import platform
import subprocess

from config import settings

ALLOWED_PREFIXES = [
    # PowerShell read-only Verben
    "Get-",
    "Test-",
    "Resolve-",
    "Measure-",
    # Netzwerk-Diagnose
    "ping",
    "tracert",
    "traceroute",
    "nslookup",
    "netstat",
    "ipconfig",
    "ifconfig",
    # Linux System
    "df ",
    "free ",
    "uptime",
    "uname",
    "lscpu",
    "lsblk",
    # systemd Diagnose (read-only)
    "systemctl status",
    "journalctl",
    "dmesg",
]


def _is_allowed(command: str) -> bool:
    cmd = command.strip()
    return any(cmd.startswith(p) for p in ALLOWED_PREFIXES)


def run_shell(command: str, timeout: int = 10) -> dict:
    if settings.shell_whitelist_enabled and not _is_allowed(command):
        return {"error": "Befehl nicht in der Whitelist", "command": command}

    is_windows = platform.system() == "Windows"
    args = (
        ["powershell", "-NoProfile", "-NonInteractive", "-Command", command]
        if is_windows
        else ["bash", "-c", command]
    )

    try:
        result = subprocess.run(
            args,
            capture_output=True,
            text=True,
            timeout=timeout,
            encoding="utf-8",
            errors="replace",
        )
        return {
            "stdout": (result.stdout or "").strip()[:2000],
            "stderr": (result.stderr or "").strip()[:500],
            "returncode": result.returncode,
            "success": result.returncode == 0,
        }
    except subprocess.TimeoutExpired:
        return {"error": f"Timeout nach {timeout}s", "command": command}
    except Exception as e:
        return {"error": str(e), "command": command}
