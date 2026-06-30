from src.checks import service_check


def test_check_services_matches_process_names_case_insensitively(monkeypatch):
    monkeypatch.setattr(
        service_check,
        "get_running_processes",
        lambda: ["python.exe", "chrome.exe"],
    )

    assert service_check.check_services(["Python.exe", "Explorer.exe"]) == {
        "Python.exe": "RUNNING",
        "Explorer.exe": "STOPPED",
    }


def test_service_health_warns_when_any_service_is_stopped():
    assert service_check.get_service_health({"python": "RUNNING"}) == "OK"
    assert service_check.get_service_health({"python": "STOPPED"}) == "WARNING"


def test_service_main_returns_warning_report_for_empty_config(monkeypatch):
    monkeypatch.setattr(service_check, "load_config", lambda: {"services": []})

    assert service_check.main() == {
        "name": "service",
        "health": "WARNING",
        "details": {},
        "error": "No services configured",
    }
