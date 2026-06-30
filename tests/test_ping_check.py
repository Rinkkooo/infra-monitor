from src.checks import ping_check


def test_check_hosts_uses_ping_result(monkeypatch):
    monkeypatch.setattr(ping_check, "ping", lambda host: host == "127.0.0.1")

    assert ping_check.check_hosts(["127.0.0.1", "192.0.2.1"]) == {
        "127.0.0.1": "UP",
        "192.0.2.1": "DOWN",
    }


def test_network_health_warns_when_any_host_is_down():
    assert ping_check.get_network_health({"a": "UP", "b": "DOWN"}) == "WARNING"


def test_ping_main_returns_warning_report_for_empty_config(monkeypatch):
    monkeypatch.setattr(ping_check, "load_config", lambda: {"hosts": []})

    assert ping_check.main() == {
        "name": "network",
        "health": "WARNING",
        "details": {},
        "error": "No hosts configured",
    }
