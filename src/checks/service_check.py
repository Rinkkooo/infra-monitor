from datetime import datetime

import psutil

from src.config_loader import load_config
from src.logger import write_log


def get_running_processes():
    processes = []

    for process in psutil.process_iter(["name"]):
        try:
            process_name = process.info.get("name")
            if process_name:
                processes.append(process_name.lower())

        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    return processes


def check_services(services):
    running_processes = get_running_processes()
    results = {}

    for service in services:
        service_normalized = service.lower()

        results[service] = (
            "RUNNING"
            if service_normalized in running_processes
            else "STOPPED"
        )

    return results


def show_services(results):
    print("\n=== SERVICE CHECK ===\n")

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    for service, status in results.items():
        message = f"{service} -> {status}"

        print(f"{service:<20} {status}")
        write_log("service_check.log", f"[{timestamp}] {message}")

    service_health = get_service_health(results)

    print("\n------------------")
    print(f"SERVICE HEALTH: {service_health}")

    write_log("service_check.log", f"[{timestamp}] SERVICE HEALTH -> {service_health}")


def get_service_health(results):
    for status in results.values():
        if status == "STOPPED":
            return "WARNING"

    return "OK"


def normalize_services(services):
    if not isinstance(services, list):
        raise ValueError("config.yaml must contain a services list")

    return [str(service).strip() for service in services if str(service).strip()]


def main():
    config = load_config()
    services = normalize_services(config.get("services", []))

    if not services:
        print("[WARNING] No services found in config.yaml")
        return {
            "name": "service",
            "health": "WARNING",
            "details": {},
            "error": "No services configured",
        }

    results = check_services(services)
    show_services(results)

    return {
        "name": "service",
        "health": get_service_health(results),
        "details": results,
    }


if __name__ == "__main__":
    main()
