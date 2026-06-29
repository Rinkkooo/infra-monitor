import platform
import subprocess
from datetime import datetime
from pathlib import Path
from src.config_loader import load_config
from src.logger import write_log


PROJECT_ROOT = Path(__file__).resolve().parent.parent


def ping(host):
    param = "-n" if platform.system() == "Windows" else "-c"

    try:
        result = subprocess.run(
            ["ping", param, "1", host],
            capture_output=True,
            text=True,
            timeout=5
        )
    except subprocess.TimeoutExpired:
        return False

    return result.returncode == 0

def get_network_health(results):
    for status in results.values():
        if status == "DOWN":
            return "WARNING"

    return "OK"

def check_hosts(hosts):
    results = {}

    for host in hosts:
        results[host] = "UP" if ping(host) else "DOWN"

    return results

def show_results(results):
    print("\n=== NETWORK CHECK ===\n")

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    for host, status in results.items():
        message = f"[{timestamp}] {host} -> {status}"

        print(f"{host:<25} {status}")
        write_log("ping_log", message)

    network_health = get_network_health(results)

    print("\n------------------")
    print(f"NETWORK HEALTH: {network_health}")

    write_log("ping.log", f"[{timestamp}] NETWORK HEALTH -> {network_health}")


def main():
    config = load_config()
    hosts = config.get("hosts", [])

    if not isinstance(hosts, list):
        raise ValueError("config.yaml must contain a hosts list")

    hosts = [str(host).strip() for host in hosts]
    hosts = [host for host in hosts if host]

    if not hosts:
        print("[ERROR] No hosts found in config.yaml")
        return "WARNING"

    results = check_hosts(hosts)
    show_results(results)

    return {
        "name": "network",
        "health": get_network_health(results),
        "details": results,
    }


if __name__ == "__main__":
    main()
