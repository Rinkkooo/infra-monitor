from datetime import datetime, timedelta

from src import prometheus_exporter


def test_health_to_value_maps_known_statuses():
    assert prometheus_exporter.health_to_value("OK") == 0
    assert prometheus_exporter.health_to_value("WARNING") == 1
    assert prometheus_exporter.health_to_value("CRITICAL") == 2
    assert prometheus_exporter.health_to_value("UNKNOWN") == -1


def test_find_system_details_returns_system_check_details():
    report = {
        "checks": [
            {"name": "http", "details": {"https://example.com": "UP"}},
            {"name": "system", "details": {"CPU": {"value": 42}}},
        ]
    }

    assert prometheus_exporter.find_system_details(report) == {"CPU": {"value": 42}}


def test_report_age_returns_non_negative_value():
    report = {
        "timestamp": (datetime.now() - timedelta(seconds=5)).strftime(
            "%Y-%m-%d %H:%M:%S"
        )
    }

    assert prometheus_exporter.get_report_age_seconds(report) >= 0


def test_metrics_endpoint_returns_no_data_when_report_is_missing(monkeypatch):
    monkeypatch.setattr(prometheus_exporter, "load_final_report", lambda: None)

    response = prometheus_exporter.metrics()
    body = response.body.decode("utf-8")

    assert response.status_code == 200
    assert "infra_monitor_overall_health -1.0" in body
    assert "infra_monitor_report_age_seconds -1.0" in body


def test_metrics_endpoint_exports_report_values(monkeypatch):
    report = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "overall_health": "WARNING",
        "checks": [
            {"name": "http", "health": "OK", "details": {}},
            {
                "name": "system",
                "health": "WARNING",
                "details": {
                    "CPU": {"value": 12.5, "status": "OK"},
                    "RAM": {"value": 75.0, "status": "WARNING"},
                },
            },
        ],
    }

    monkeypatch.setattr(prometheus_exporter, "load_final_report", lambda: report)

    response = prometheus_exporter.metrics()
    body = response.body.decode("utf-8")

    assert response.status_code == 200
    assert "infra_monitor_overall_health 1.0" in body
    assert 'infra_monitor_check_status{check_name="http"} 0.0' in body
    assert 'infra_monitor_check_status{check_name="system"} 1.0' in body
    assert 'infra_monitor_system_metric_percent{metric="cpu"} 12.5' in body
    assert 'infra_monitor_system_metric_percent{metric="ram"} 75.0' in body
