# Infrastructure Monitoring Toolkit

A Python-based infrastructure monitoring toolkit for checking system resources, running services, network availability, and HTTP endpoints.

## Features

- CPU, RAM, and disk usage monitoring
- Running process/service checks
- Ping/network availability checks
- HTTP endpoint status checks
- YAML-based configuration
- Separate log files for each check
- JSON report generation
- Overall health calculation
- CLI arguments for selective checks

## Tech Stack

- Python
- psutil
- requests
- PyYAML
- argparse
- JSON
- YAML

## Project Structure

```text
infra-monitor/
├── config.yaml
├── requirements.txt
├── README.md
├── logs/
├── reports/
└── src/
    ├── main.py
    ├── config_loader.py
    ├── logger.py
    ├── alert_manager.py
    └── checks/
        ├── __init__.py
        ├── system_monitor.py
        ├── service_check.py
        ├── ping_check.py
        └── http_check.py


Installation
pip install -r requirements.txt
Configuration

Example config.yaml:

hosts:
  - 8.8.8.8
  - 1.1.1.1
  - google.com

http:
  - https://google.com
  - https://github.com

services:
  - explorer.exe
  - python.exe
  - chrome.exe

thresholds:
  cpu_warning: 70
  cpu_critical: 90
  ram_warning: 80
  ram_critical: 90
  disk_warning: 80
  disk_critical: 90
Usage

Run all checks:

python src/main.py

Run only system check:

python src/main.py --only system

Run only service check:

python src/main.py --only service

Run only network check:

python src/main.py --only network

Run only HTTP check:

python src/main.py --only http
Output Example
Starting Infrastructure Monitoring Toolkit ...

=== SYSTEM REPORT ===

CPU       37.4%   OK
RAM       81.1%   WARNING
DISK      32.1%   OK

---------------------
SYSTEM HEALTH: WARNING

=== SERVICE CHECK ===

explorer.exe         RUNNING
python.exe           RUNNING
chrome.exe           RUNNING

------------------
SERVICE HEALTH: OK

=== NETWORK CHECK ===

8.8.8.8                  UP
1.1.1.1                  UP
google.com               UP

------------------
NETWORK HEALTH: OK

=== HTTP CHECK ===

https://google.com                  UP
https://github.com                  UP

------------------
HTTP HEALTH: OK

=====================
OVERALL HEALTH: WARNING
=====================
Reports

The tool generates JSON reports in the reports/ directory:

reports/final_report.json
reports/system_report.json

Example final report:

{
    "timestamp": "2026-06-20 18:30:00",
    "overall_health": "WARNING",
    "checks": [
        {
            "name": "system",
            "health": "WARNING",
            "details": {}
        }
    ]
}
Logs

Each check writes logs to the logs/ directory:

logs/system_monitor.log
logs/service_check.log
logs/ping.log
logs/http_check.log
Roadmap
Docker support
Linux systemd service support
Telegram alerting
Webhook notifications
Prometheus metrics export
Grafana dashboard


## Docker Usage

Build the Docker image:

```bash
docker build -t infra-monitor .

Run all checks:

docker run --rm infra-monitor

Run only HTTP check:

docker run --rm infra-monitor python src/main.py --only http

Run only system check:

docker run --rm infra-monitor python src/main.py --only system

Note: service/process checks inside Docker inspect processes inside the container, not the host operating system.


## Project Status

Current version: v0.3

Implemented:

- Modular check structure
- YAML configuration
- Logging
- JSON reports
- CLI arguments
- Docker support

## Learning Goals

This project is used to practice Python automation, infrastructure monitoring, Git, Docker, and DevOps fundamentals.