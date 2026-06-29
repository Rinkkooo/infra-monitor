import json
import platform
import psutil
from datetime import datetime
from pathlib import Path
from src.alert_manager import send_alert
from src.config_loader import load_config
from src.logger import write_log as write_log_ile


LOG_DIR = Path("logs")
LOG_FILE = LOG_DIR / "system_monitor.log"

REPORT_DIR = Path("reports")
REPORT_FILE = REPORT_DIR / "system_report.json"


def get_status(value, warning, critical):
    if value >= critical:
        return "CRITICAL"
    elif value >= warning:
        return "WARNING"
    return "OK"


def collect_metrics():
    disk_path = "C:\\" if platform.system() == "Windows" else "/"

    return {
        "CPU": psutil.cpu_percent(interval=1),
        "RAM": psutil.virtual_memory().percent,
        "DISK": psutil.disk_usage(disk_path).percent
    }


def build_results(metrics, thresholds):
    results = {}

    for metric_name, value in metrics.items():
        warning_key = f"{metric_name.lower()}_warning"
        critical_key = f"{metric_name.lower()}_critical"

        results[metric_name] = {
            "value": value,
            "status": get_status(
                value,
                thresholds[warning_key],
                thresholds[critical_key]
            )
        }

    return results


def get_system_health(results):
    system_status = "OK"

    for data in results.values():
        if data["status"] == "CRITICAL":
            system_status = "CRITICAL"
            break
        elif data["status"] == "WARNING":
            system_status = "WARNING"

    return system_status


def build_report(results):
    return {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "system_health": get_system_health(results),
        "metrics": results
    }


def show_report(report):
    print("\n=== SYSTEM REPORT ===\n")

    for metric, data in report["metrics"].items():
        print(
            f"{metric:<8}"
            f"{data['value']:>6}%   "
            f"{data['status']}"
        )

    print("\n---------------------")
    print(f"SYSTEM HEALTH: {report['system_health']}")


def write_log(report):
    write_log_ile(
        "system_monitor.log",
        json.dumps(report, ensure_ascii=False)
    )
        


def save_json_report(report):
    REPORT_DIR.mkdir(exist_ok=True)

    with open(REPORT_FILE, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)


def main():
    config = load_config()
    thresholds = config["thresholds"]

    metrics = collect_metrics()
    results = build_results(metrics, thresholds)
    report = build_report(results)

    show_report(report)
    send_alert(report)
    write_log(report)
    save_json_report(report)

    return {
    "name": "system",
    "health": report["system_health"],
    "details": report["metrics"]
    }


if __name__ == "__main__":
    main()
