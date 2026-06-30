from src.checks.system_monitor import build_results, get_status, get_system_health


def test_get_status_uses_warning_and_critical_thresholds():
    assert get_status(20, warning=70, critical=90) == "OK"
    assert get_status(75, warning=70, critical=90) == "WARNING"
    assert get_status(95, warning=70, critical=90) == "CRITICAL"


def test_build_results_maps_metrics_to_thresholds():
    metrics = {"CPU": 10, "RAM": 85, "DISK": 95}
    thresholds = {
        "cpu_warning": 70,
        "cpu_critical": 90,
        "ram_warning": 80,
        "ram_critical": 90,
        "disk_warning": 80,
        "disk_critical": 90,
    }

    results = build_results(metrics, thresholds)

    assert results["CPU"]["status"] == "OK"
    assert results["RAM"]["status"] == "WARNING"
    assert results["DISK"]["status"] == "CRITICAL"


def test_system_health_prioritizes_critical_over_warning():
    results = {
        "CPU": {"value": 20, "status": "OK"},
        "RAM": {"value": 85, "status": "WARNING"},
        "DISK": {"value": 95, "status": "CRITICAL"},
    }

    assert get_system_health(results) == "CRITICAL"
