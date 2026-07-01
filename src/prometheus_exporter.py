import json
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, Response
from prometheus_client import CollectorRegistry, Gauge, generate_latest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
FINAL_REPORT_FILE = PROJECT_ROOT / "reports" / "final_report.json"

app = FastAPI()


def health_to_value(health):
    if health == "OK":
        return 0
    if health == "WARNING":
        return 1
    if health == "CRITICAL":
        return 2
    return -1


def load_final_report():
    if not FINAL_REPORT_FILE.exists():
        return None

    with open(FINAL_REPORT_FILE, encoding="utf-8") as file:
        return json.load(file)


def parse_report_timestamp(timestamp):
    if not timestamp:
        return None

    try:
        return datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return None


def get_report_age_seconds(report):
    report_time = parse_report_timestamp(report.get("timestamp"))

    if report_time is None:
        return -1

    return max(0, (datetime.now() - report_time).total_seconds())


def find_system_details(report):
    for check in report.get("checks", []):
        if check.get("name") == "system":
            return check.get("details", {})

    return {}


@app.get("/")
def root():
    return {"status": "ok", "service": "infra-monitor-exporter"}


@app.get("/metrics")
def metrics():
    registry = CollectorRegistry()

    overall_health_metric = Gauge(
        "infra_monitor_overall_health",
        "Overall health status: 0 OK, 1 WARNING, 2 CRITICAL",
        registry=registry,
    )

    check_status_metric = Gauge(
        "infra_monitor_check_status",
        "Check status: 0 OK, 1 WARNING, 2 CRITICAL",
        ["check_name"],
        registry=registry,
    )

    report_age_metric = Gauge(
        "infra_monitor_report_age_seconds",
        "Age of the latest final report in seconds",
        registry=registry,
    )

    system_metric = Gauge(
        "infra_monitor_system_metric_percent",
        "System metric value in percent",
        ["metric"],
        registry=registry,
    )

    report = load_final_report()

    if report is None:
        overall_health_metric.set(-1)
        report_age_metric.set(-1)
    else:
        overall_health_metric.set(
            health_to_value(report.get("overall_health"))
        )
        report_age_metric.set(get_report_age_seconds(report))

        for check in report.get("checks", []):
            check_status_metric.labels(
                check_name=check.get("name", "unknown")
            ).set(
                health_to_value(check.get("health"))
            )

        for metric_name, metric_data in find_system_details(report).items():
            system_metric.labels(metric=metric_name.lower()).set(
                metric_data.get("value", 0)
            )

    return Response(
        content=generate_latest(registry),
        media_type="text/plain",
    )
