import platform
import psutil

def get_system_info():
    return {
        "os": platform.system(),
        "release": platform.release(),
        "cpu": psutil.cpu_count(logical=True),
        "ram_total": round(
            psutil.virtual_memory().total / (1024**3),
            2
        ),
        "ram_used_percent": psutil.virtual_memory().percent
    }


if __name__ == "__main__":
    info = get_system_info()

    for key, value in info.items():
        print(f"{key}: {value}")