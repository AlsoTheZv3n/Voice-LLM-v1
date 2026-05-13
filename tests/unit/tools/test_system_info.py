"""system_info Tool Tests (Phase 4.7)."""

from tools.system_info import get_system_info


def test_get_cpu_info() -> None:
    result = get_system_info("cpu")
    assert "cpu" in result
    assert 0 <= result["cpu"]["percent"] <= 100
    assert result["cpu"]["cores_logical"] >= 1


def test_get_ram_info() -> None:
    result = get_system_info("ram")
    assert "ram" in result
    assert result["ram"]["total_gb"] > 0
    assert 0 <= result["ram"]["used_percent"] <= 100


def test_get_disk_info() -> None:
    result = get_system_info("disk")
    assert "disk" in result
    assert result["disk"]["total_gb"] > 0


def test_get_processes_info() -> None:
    result = get_system_info("processes")
    assert isinstance(result["processes"], list)
    assert len(result["processes"]) <= 10


def test_get_all_info() -> None:
    result = get_system_info("all")
    for key in ("cpu", "ram", "disk", "processes"):
        assert key in result
