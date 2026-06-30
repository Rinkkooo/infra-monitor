# Infrastructure Monitoring Toolkit

A Docker-ready Python CLI for lightweight infrastructure health checks.

The toolkit collects local system metrics, checks running processes, verifies
network reachability, probes HTTP endpoints, writes structured JSON reports, and
can send Telegram alerts when the overall health is degraded.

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
    checks/
      system_monitor.py
      service_check.py
      ping_check.py
      http_check.py
  tests/
    test_config_loader.py
    test_http_check.py
    test_main.py
    test_ping_check.py
    test_service_check.py
    test_system_monitor.py
  config.yaml
  config.docker.yaml
  Dockerfile
  requirements.txt
  requirements-dev.txt
  pyproject.toml
```

## Installation

Create and activate a virtual environment, then install dependencies:

```bash
python -m venv .venv
python -m pip install -r requirements-dev.txt
```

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

## Scheduled Runs

Example cron entries:

```cron
0 * * * * docker run --rm infra-monitor
*/15 * * * * docker run --rm infra-monitor python -m src.main --config config.docker.yaml --only http --no-alerts
0 * * * * docker run --rm infra-monitor >> ~/infra-monitor-cron.log 2>&1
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
structured reporting, Docker packaging, CI/CD basics, and practical monitoring
workflows that can be integrated with cron, CI jobs, or simple operations
scripts.

## Roadmap

- Add Prometheus metrics export
- Add webhook alert provider
- Add systemd deployment example for Linux hosts
- Add coverage reporting in CI

## Scheduled execution with cron

The project can be executed on schedule using cron inside WSL or Linux.

Example: run monitoring every 15 minutes:

```cron
*/15 * * * * cd /mnt/c/Users/User/Documents/petproj/infra-monitor && docker compose run --rm monitor >> ~/infra-monitor-cron.log 2>&1

Example: run backup every day at midnight:
0 0 * * * cd /mnt/c/Users/User/Documents/petproj/infra-monitor && docker compose run --rm backup >> ~/infra-monitor-backup.log 2>&1

Check cron logs
tail -n 80 ~/infra-monitor-cron.log
tail -n 80 ~/infra-monitor-backup.log


## Prometheus Exporter

The project includes a basic Prometheus-compatible metrics exporter.

Run exporter locally:

```bash
python -m uvicorn src.prometheus_exporter:app --host 0.0.0.0 --port 8000

Available endpoints:

http://localhost:8000/
http://localhost:8000/metrics

Metric values:

0  = OK
1  = WARNING
2  = CRITICAL
-1 = NO DATA