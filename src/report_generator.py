import json
from datetime import datetime
from pathlib import Path

from src.checks.system_monitor import collect_metrics, get_status, load_config


REPORT_DIR = Path("reports")
REPORT_FILE = REPORT_DIR / "system_report.json"


def generate_report():
    config = load_config()
    thresholds = config["thresholds"]
    metrics = collect_metrics()

    report = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "metrics": {}
    }

    for metric_name, value in metrics.items():
        warning_key = f"{metric_name.lower()}_warning"
        critical_key = f"{metric_name.lower()}_critical"

        report["metrics"][metric_name] = {
            "value": value,
            "status": get_status(
                value,
                thresholds[warning_key],
                thresholds[critical_key]
            )
        }

    return report


def save_report(report):
    REPORT_DIR.mkdir(exist_ok=True)

    with open(REPORT_FILE, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)


if __name__ == "__main__":
    report = generate_report()
    save_report(report)

    print("Report generated:")
    print(json.dumps(report, indent=4))