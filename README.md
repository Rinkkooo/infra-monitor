# Infrastructure Monitoring Toolkit

A Python-based infrastructure monitoring toolkit for checking system resources, running services, network availability, and HTTP endpoints.

## Features

* CPU, RAM, and disk usage monitoring
* Running process/service checks
* Ping/network availability checks
* HTTP endpoint status checks
* YAML-based configuration
* Separate log files for each check
* JSON report generation
* Overall health calculation
* CLI arguments for selective checks
* Docker support
* GitHub Actions CI
* Pytest tests
* Ruff linting

## Tech Stack

* Python
* psutil
* requests
* PyYAML
* argparse
* pytest
* Ruff
* Docker
* GitHub Actions
* JSON
* YAML

## Project Structure

```text
infra-monitor/
├── .github/
│   └── workflows/
│       └── python-check.yml
├── tests/
│   └── test_main.py
├── config.yaml
├── requirements.txt
├── README.md
├── Dockerfile
├── .gitignore
├── logs/
├── reports/
└── src/
    ├── __init__.py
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
```

## Installation

Install dependencies:

```bash
pip install -r requirements.txt
```

## Configuration

Example `config.yaml`:

```yaml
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
```

## Usage

Run all checks:

```bash
python -m src.main
```

Run only system check:

```bash
python -m src.main --only system
```

Run only service check:

```bash
python -m src.main --only service
```

Run only network check:

```bash
python -m src.main --only network
```

Run only HTTP check:

```bash
python -m src.main --only http
```

## Output Example

```text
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
```

## Reports

The tool generates JSON reports in the `reports/` directory:

```text
reports/final_report.json
reports/system_report.json
```

Example `final_report.json`:

```json
{
    "timestamp": "2026-06-20 18:30:00",
    "overall_health": "WARNING",
    "checks": [
        {
            "name": "system",
            "health": "WARNING",
            "details": {
                "CPU": {
                    "value": 37.4,
                    "status": "OK"
                },
                "RAM": {
                    "value": 81.1,
                    "status": "WARNING"
                },
                "DISK": {
                    "value": 32.1,
                    "status": "OK"
                }
            }
        }
    ]
}
```

## Logs

Each check writes logs to the `logs/` directory:

```text
logs/system_monitor.log
logs/service_check.log
logs/ping.log
logs/http_check.log
```

## Docker Usage

Build the Docker image:

```bash
docker build -t infra-monitor .
```

Run all checks:

```bash
docker run --rm infra-monitor
```

Run only HTTP check:

```bash
docker run --rm infra-monitor python -m src.main --only http
```

Run only system check:

```bash
docker run --rm infra-monitor python -m src.main --only system
```

Note: service/process checks inside Docker inspect processes inside the container, not the host operating system.

## Testing

Run tests:

```bash
python -m pytest
```

## Linting

Run Ruff lint check:

```bash
python -m ruff check src tests
```

Automatically fix simple Ruff issues:

```bash
python -m ruff check src tests --fix
```

## CI/CD

This project uses GitHub Actions to automatically check the code on every push and pull request to the `main` branch.

The CI pipeline includes:

* Installing Python dependencies
* Running Ruff lint checks
* Checking Python syntax
* Running pytest tests
* Running the application
* Building the Docker image

Workflow file:

```text
.github/workflows/python-check.yml
```

## Project Status

Current version: v0.5

Implemented:

* Modular check structure
* YAML configuration
* Logging
* JSON reports
* CLI arguments
* Docker support
* GitHub repository
* GitHub Actions CI
* Pytest tests
* Ruff linting

## Learning Goals

This project is used to practice Python automation, infrastructure monitoring, Git, Docker, CI/CD, and DevOps fundamentals.

## Roadmap

* Linux systemd service support
* Scheduled runs with cron
* Telegram alerting
* Webhook notifications
* Prometheus metrics export
* Grafana dashboard
* Deployment to VPS

## Scheduled Run with Cron

The monitoring toolkit can be executed automatically on Linux using `cron`.

Example: run all checks every hour using Docker:

```cron
0 * * * * docker run --rm infra-monitor

Example: run only HTTP checks every 15 minutes:
*/15 * * * * docker run --rm infra-monitor python -m src.main --only http

Example: run all checks and save output to a log file:
0 * * * * docker run --rm infra-monitor >> ~/infra-monitor-cron.log 2>&1

Cron format:
minute hour day month weekday command

Examples:
*/5 * * * *     every 5 minutes
0 * * * *       every hour
0 9 * * *       every day at 09:00
0 */2 * * *     every 2 hours

Note: when running inside Docker, service/process checks inspect processes inside the container, not the host operating system.

Note: Cron execution was tested in WSL Ubuntu with Docker Desktop WSL integration enabled.
For WSL usage, Docker Desktop must be running and WSL integration must be enabled for the Ubuntu distribution.