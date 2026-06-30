import json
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

    with open(FINAL_REPORT_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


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

    report = load_final_report()

    if report is None:
        overall_health_metric.set(-1)
    else:
        overall_health_metric.set(
            health_to_value(report.get("overall_health"))
        )

        for check in report.get("checks", []):
            check_status_metric.labels(
                check_name=check.get("name", "unknown")
            ).set(
                health_to_value(check.get("health"))
            )

    return Response(
        content=generate_latest(registry),
        media_type="text/plain",
    )