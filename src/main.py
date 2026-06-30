import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

from src.checks.http_check import main as run_http_check
from src.checks.ping_check import main as run_ping_check
from src.checks.service_check import main as run_service_check
from src.checks.system_monitor import main as run_system_monitor
from src.config_loader import get_config_path, set_config_file
from src.telegram_alert import send_telegram_message

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REPORT_DIR = PROJECT_ROOT / "reports"
FINAL_REPORT_FILE = REPORT_DIR / "final_report.json"
EXIT_CODES = {
    "OK": 0,
    "WARNING": 1,
    "CRITICAL": 2,
}


def get_overall_health(statuses):
    if "CRITICAL" in statuses:
        return "CRITICAL"

    if "WARNING" in statuses:
        return "WARNING"

    return "OK"


def save_final_report(report):
    REPORT_DIR.mkdir(exist_ok=True)

    with open(FINAL_REPORT_FILE, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Infrastructure Monitoring Toolkit"
    )

    parser.add_argument(
        "--only",
        choices=["system", "service", "network", "http", "all"],
        default="all",
        help="Run only selected check"
    )

    parser.add_argument(
        "--config",
        default="config.yaml",
        help="Path to config file"
    )

    parser.add_argument(
        "--no-alerts",
        action="store_true",
        help="Do not send Telegram alerts"
    )

    parser.add_argument(
        "--fail-on-alert",
        action="store_true",
        help="Return a non-zero exit code for WARNING or CRITICAL results"
    )

    return parser.parse_args()


def main():
    print("Starting Infrastructure Monitoring Toolkit ...")

    args = parse_args()
    set_config_file(args.config)
    print(f"Using config: {get_config_path().name}")
    checks = []

    if args.only in ["system", "all"]:
        checks.append(run_system_monitor())

    if args.only in ["service", "all"]:
        checks.append(run_service_check())

    if args.only in ["network", "all"]:
        checks.append(run_ping_check())

    if args.only in ["http", "all"]:
        checks.append(run_http_check())

    if not checks:
        print("[ERROR] No checks were executed")
        return

    statuses = [check["health"] for check in checks]
    overall_health = get_overall_health(statuses)

    final_report = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "overall_health": overall_health,
        "checks": checks
    }

    save_final_report(final_report)

    if overall_health in ["WARNING", "CRITICAL"] and not args.no_alerts:
        message = (
            f"Infra Monitor Alert\n"
            f"Status: {overall_health}\n"
            f"Config: {args.config}\n"
            f"Time: {final_report['timestamp']}"
        )

        send_telegram_message(message)

    print("\n=====================")
    print(f"OVERALL HEALTH: {overall_health}")
    print("=====================")

    if args.fail_on_alert:
        return EXIT_CODES[overall_health]

    return 0


if __name__ == "__main__":
    sys.exit(main())
