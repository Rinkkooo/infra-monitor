from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
LOG_DIR = PROJECT_ROOT / "logs"


def write_log(filename, message):
    LOG_DIR.mkdir(exist_ok=True)

    log_file = LOG_DIR / filename

    with open(log_file, "a", encoding="utf-8") as file:
        file.write(message + "\n")