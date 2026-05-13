"""services Tool Tests (Phase 4.7).

Plattform-spezifisch - testet status auf einem Dienst der praktisch immer existiert.
"""

import platform

import pytest

from tools.services import manage_service


def test_unknown_action_returns_error() -> None:
    result = manage_service("foo", "explode")
    assert "error" in result


@pytest.mark.skipif(platform.system() != "Windows", reason="Windows-spezifischer Dienst")
def test_status_existing_windows_service() -> None:
    # "Themes" ist auf praktisch jedem Windows-System vorhanden
    result = manage_service("Themes", "status")
    assert result["service"] == "Themes"
    assert result["action"] == "status"
    assert "success" in result


@pytest.mark.skipif(platform.system() == "Windows", reason="Linux/systemctl-spezifisch")
def test_status_existing_linux_service() -> None:
    result = manage_service("dbus", "status")
    assert result["service"] == "dbus"
    assert "output" in result or "error" in result


def test_status_nonexisting_service() -> None:
    result = manage_service("definitely-not-a-service-xyz-123", "status")
    assert "service" in result
