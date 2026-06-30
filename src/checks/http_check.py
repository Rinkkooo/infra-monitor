from datetime import datetime

import requests

from src.config_loader import load_config
from src.logger import write_log


def check_url(url):
    try:
        response = requests.get(url, timeout=5)
        if 200 <= response.status_code < 400:
            return "UP"
    except requests.exceptions.RequestException:
        return "DOWN"

    return "BAD_STATUS"


def check_urls(urls):
    results = {}

    for url in urls:
        results[url] = check_url(url)

    return results


def get_http_health(results):
    for status in results.values():
        if status in ["DOWN", "BAD_STATUS"]:
            return "WARNING"

    return "OK"


def normalize_urls(urls):
    if not isinstance(urls, list):
        raise ValueError("config.yaml must contain a http list")

    return [str(url).strip() for url in urls if str(url).strip()]


def show_results(results):
    print("\n=== HTTP CHECK ===\n")

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    for url, status in results.items():
        message = f"[{timestamp}] {url} -> {status}"

        print(f"{url:<35} {status}")
        write_log("http_check.log", message)

    http_health = get_http_health(results)

    print("\n---------------")
    print(f"HTTP HEALTH: {http_health}")

    write_log("http_check.log", f"[{timestamp}] HTTP HEALTH -> {http_health}")


def main():
    config = load_config()
    urls = normalize_urls(config.get("http", []))

    if not urls:
        print("[WARNING] No URLs found in config.yaml")
        return {
            "name": "http",
            "health": "WARNING",
            "details": {},
            "error": "No URLs configured",
        }

    results = check_urls(urls)
    show_results(results)

    return {
        "name": "http",
        "health": get_http_health(results),
        "details": results,
    }


if __name__ == "__main__":
    main()
