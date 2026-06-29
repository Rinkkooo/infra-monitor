import yaml
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = PROJECT_ROOT / "config.yaml"


def set_config_file(config_file):
    global CONFIG_PATH

    config_path = Path(config_file)

    if not config_path.is_absolute():
        config_path = PROJECT_ROOT / config_path

    CONFIG_PATH = config_path


def load_config():
    if not CONFIG_PATH.exists():
        raise FileNotFoundError(f"{CONFIG_PATH.name} not found")
    
    with open(CONFIG_PATH, "r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    if not isinstance(config, dict):
        raise ValueError(f"{CONFIG_PATH.name} is empty ot has invalid format")
    
    return config

def get_config_section(section_name, default = None):
    config = load_config()
    return config.get(section_name, default)

def get_config_path():
    return CONFIG_PATH