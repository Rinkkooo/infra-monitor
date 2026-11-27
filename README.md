# Infrastructure Monitoring Toolkit

![Python CI](https://github.com/Rinkkooo/infra-monitor/actions/workflows/python-check.yml/badge.svg)

A Docker-ready Python CLI for lightweight infrastructure health checks.

The toolkit collects local system metrics, checks running processes, verifies
network reachability, probes HTTP endpoints, writes structured JSON reports, and
can send Telegram alerts when the overall health is degraded.

## Quick start

With Python 3.12, create and activate a virtual environment, then run:

```bash
python -m pip install -r requirements.txt
python -m src.main --no-alerts
```

For the Docker monitoring stack, first copy `.env.example` to `.env`. Leave the Telegram values empty unless you explicitly want notifications. Start the stack with `docker compose up --build` and open Grafana at `http://localhost:3000`.

The stack is intended for a trusted local development environment. The Compose configuration publishes ports on all interfaces by default; do not expose it directly to the internet. Container-based system and process checks do not represent unrestricted host monitoring. Monitoring commands run once; use the documented scheduling example for recurring checks.

## Features

- CPU, RAM, and disk usage checks with configurable warning/critical thresholds
- Process checks for required local services
- Ping checks for hosts and DNS names
- HTTP endpoint checks for 2xx/3xx responses
- YAML-based configuration
- JSON report generation
- Per-check log files
- Overall health aggregation: `OK`, `WARNING`, `CRITICAL`
- Optional Telegram alerts via environment variables
- CLI filters for running one check or the full suite
- Docker support
- Docker Compose monitoring stack with Prometheus and Grafana
- Prometheus-compatible metrics exporter
- Automated backup command for logs and reports
- GitHub Actions CI with Ruff, compile checks, pytest, and Docker build
- Automated tests for health logic, config loading, and check behavior

## Tech Stack

- Python 3.12
- psutil
- requests
- PyYAML
- python-dotenv
- pytest
- Ruff
- Docker
- Docker Compose
- Prometheus
- Grafana
- FastAPI
- GitHub Actions

## Architecture

```text
infra-monitor/
  .github/workflows/python-check.yml
  src/
    main.py
    config_loader.py
    logger.py
    telegram_alert.py
    alert_manager.py
    backup_manager.py
    prometheus_exporter.py
    checks/
      system_monitor.py
      service_check.py
      ping_check.py
      http_check.py
  grafana/
    provisioning/
    dashboards/
  tests/
    test_config_loader.py
    test_http_check.py
    test_main.py
    test_ping_check.py
    test_service_check.py
    test_system_monitor.py
  config.yaml
  config.docker.yaml
  docker-compose.yml
  prometheus.yml
  Dockerfile
  requirements.txt
  requirements-dev.txt
  pyproject.toml
```

## Installation

Create and activate a virtual environment before installing dependencies. For example, on Linux or WSL:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
```

On Windows PowerShell, activate with `.\.venv\Scripts\Activate.ps1` instead.

For runtime-only installation:

```bash
python -m pip install -r requirements.txt
```

## Configuration

Edit `config.yaml`:

```yaml
hosts:
  - 8.8.8.8
  - 1.1.1.1
  - google.com

http:
  - https://google.com
  - https://github.com
  - https://example.com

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

Run a single check:

```bash
python -m src.main --only system
python -m src.main --only service
python -m src.main --only network
python -m src.main --only http
```

Use a custom config file:

```bash
python -m src.main --config config.docker.yaml
```

Disable Telegram alerts for local tests or CI:

```bash
python -m src.main --no-alerts
```

Return non-zero exit codes for automation:

```bash
python -m src.main --fail-on-alert
```

Exit codes with `--fail-on-alert`:

```text
0  OK
1  WARNING
2  CRITICAL
```

## Output Example

```text
Starting Infrastructure Monitoring Toolkit ...
Using config: config.yaml

=== SYSTEM REPORT ===

CPU       37.4%   OK
RAM       81.1%   WARNING
DISK      32.1%   OK

---------------------
SYSTEM HEALTH: WARNING

=== SERVICE CHECK ===

explorer.exe          RUNNING
python.exe            RUNNING
chrome.exe            RUNNING

------------------
SERVICE HEALTH: OK

=====================
OVERALL HEALTH: WARNING
=====================
```

## Reports And Logs

Reports are written to `reports/`:

```text
reports/final_report.json
reports/system_report.json
```

Logs are written to `logs/`:

```text
logs/system_monitor.log
logs/service_check.log
logs/ping.log
logs/http_check.log
```

Generated logs and reports are ignored by git.

## Telegram Alerts

Copy `.env.example` to `.env` and set:

```env
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TELEGRAM_CHAT_ID=your_telegram_chat_id
```

Alerts are sent when the overall status is `WARNING` or `CRITICAL`.

## Docker

Build the image:

```bash
docker build -t infra-monitor .
```

Run all checks with the Docker config:

```bash
docker run --rm infra-monitor
```

Run a single check:

```bash
docker run --rm infra-monitor python -m src.main --config config.docker.yaml --only http
```

Note: process checks inside Docker inspect processes inside the container, not
the host operating system.

## Docker Compose Stack

Start the monitoring stack:

```bash
docker compose up --build
```

The stack includes:

- `monitor`: runs the full monitoring command
- `monitor-http`: runs only HTTP checks
- `backup`: archives logs and reports
- `exporter`: exposes Prometheus metrics on port `8000`
- `prometheus`: scrapes the exporter on port `9090`
- `grafana`: serves dashboards on port `3000`

Useful URLs:

```text
Exporter:   http://localhost:8000/
Metrics:    http://localhost:8000/metrics
Prometheus: http://localhost:9090
Grafana:    http://localhost:3000
```

Grafana is provisioned with a Prometheus datasource and an `Infra Monitor`
dashboard.

## Prometheus Metrics

The exporter reads `reports/final_report.json` and exposes these metrics:

```text
infra_monitor_overall_health
infra_monitor_check_status{check_name="system|service|network|http"}
infra_monitor_report_age_seconds
infra_monitor_system_metric_percent{metric="cpu|ram|disk"}
```

Health values:

```text
0   OK
1   WARNING
2   CRITICAL
-1  NO DATA
```

Run the exporter locally:

```bash
python -m uvicorn src.prometheus_exporter:app --host 0.0.0.0 --port 8000
```

## Backups

Create a backup of logs and reports:

```bash
python -m src.backup_manager
```

With Docker Compose:

```bash
docker compose run --rm backup
```

Backups are written to `backups/` and old archives are removed after seven days.

## Scheduled Runs

Example cron entries for Linux or WSL:

```cron
*/15 * * * * cd /path/to/infra-monitor && docker compose run --rm monitor >> ~/infra-monitor-cron.log 2>&1
0 0 * * * cd /path/to/infra-monitor && docker compose run --rm backup >> ~/infra-monitor-backup.log 2>&1
```

Check cron logs:

```bash
tail -n 80 ~/infra-monitor-cron.log
tail -n 80 ~/infra-monitor-backup.log
```

## Development

Run tests:

```bash
python -m pytest
```

Run linting:

```bash
python -m ruff check src tests
```

Auto-fix simple lint issues:

```bash
python -m ruff check src tests --fix
```

Run syntax checks:

```bash
python -m compileall src
```

## CI

The GitHub Actions pipeline runs on pushes and pull requests to `main`.

It performs:

- dependency installation
- Ruff linting
- Python syntax checks
- pytest
- application smoke test
- Docker image build

## Portfolio Summary

This project demonstrates Python automation, CLI design, YAML configuration,
structured reporting, Docker packaging, CI/CD basics, Prometheus metrics,
Grafana dashboards, and practical monitoring workflows that can be integrated
with cron, CI jobs, or simple operations scripts.

## Roadmap

- Add webhook alert provider
- Add systemd deployment example for Linux hosts
- Add coverage reporting in CI
