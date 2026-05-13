"""shell Tool Tests (Phase 4.7).

Testet Whitelist-Verhalten plattform-unabhaengig.
"""

import platform

from tools.shell import _is_allowed, run_shell


def test_whitelist_allows_get_prefix() -> None:
    assert _is_allowed("Get-Process")
    assert _is_allowed("Get-Service")


def test_whitelist_allows_ping() -> None:
    assert _is_allowed("ping localhost")


def test_whitelist_blocks_destructive() -> None:
    assert not _is_allowed("rm -rf /")
    assert not _is_allowed("Remove-Item C:\\Windows")
    assert not _is_allowed("Stop-Service foo")


def test_run_shell_blocks_unsafe_command() -> None:
    result = run_shell("rm -rf /")
    assert "error" in result
    assert "Whitelist" in result["error"]


def test_run_shell_runs_allowed_command() -> None:
    # ping localhost ist plattform-unabhaengig in der Whitelist
    flag = "-n" if platform.system() == "Windows" else "-c"
    result = run_shell(f"ping {flag} 1 127.0.0.1", timeout=10)
    # Wenn ping ausgefuehrt wurde, gibt es kein Whitelist-Error
    assert "Whitelist" not in result.get("error", "")
    assert "returncode" in result or "error" in result
