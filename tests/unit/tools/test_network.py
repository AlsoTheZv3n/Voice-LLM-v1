"""network Tool Tests (Phase 4.7)."""

from tools.network import network_diagnose


def test_dns_resolves_localhost() -> None:
    result = network_diagnose("dns", "localhost")
    assert result["resolved"] is True
    assert "ip" in result


def test_dns_unknown_host_returns_unresolved() -> None:
    result = network_diagnose("dns", "this-host-does-not-exist.invalid")
    assert result["resolved"] is False
    assert "error" in result


def test_port_check_known_open_port() -> None:
    # 5434 ist die laufende pgvector-DB
    result = network_diagnose("port_check", "127.0.0.1", port=5434)
    assert result["target"] == "127.0.0.1"
    assert result["port"] == 5434
    assert "open" in result


def test_port_check_closed_port() -> None:
    result = network_diagnose("port_check", "127.0.0.1", port=1)  # i.d.R. zu
    assert result["open"] is False


def test_port_check_missing_port_errors() -> None:
    result = network_diagnose("port_check", "127.0.0.1")
    assert "error" in result


def test_unknown_action_returns_error() -> None:
    result = network_diagnose("unknown", "localhost")
    assert "error" in result
