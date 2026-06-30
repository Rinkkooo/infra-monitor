import tarfile
from datetime import datetime, timedelta
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
LOGS_DIR = PROJECT_ROOT / "logs"    
REPORTS_DIR = PROJECT_ROOT / "reports"
BACKUP_DIR = PROJECT_ROOT / "backups"

RETENTION_DAY = 7

def create_backup():
    BACKUP_DIR.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d-%H-%M-%S")
    backup_file = BACKUP_DIR / f"infra-monitor-backupt-{timestamp}.tar.gz"

    with tarfile.open(backup_file, "w:gz") as tar:
        if LOGS_DIR.exists():
            tar.add(LOGS_DIR, arcname="logs")
        
        if REPORTS_DIR.exists():
            tar.add(REPORTS_DIR, arcname="reports")

    print(f"Backup created: {backup_file}")
    return backup_file

def cleanup_old_backups():
    if not BACKUP_DIR.exists():
        return
    
    cutoff_date = datetime.now() - timedelta(days=RETENTION_DAY)

    for backup_file in BACKUP_DIR.glob("*.tar.gz"):
        file_modified_time = datetime.fromtimestamp(
        backup_file.stat().st_mtime
        )

        if file_modified_time < cutoff_date:
            backup_file.unlink()
            print(f"Old backup removed: {backup_file}")


def main():
    print('Starting backup manager ...')
    create_backup()
    cleanup_old_backups()
    print("Backup manager finished")

if __name__ == "__main__":
    main()