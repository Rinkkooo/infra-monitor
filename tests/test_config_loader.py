import pytest

from src import config_loader


def test_load_config_reads_yaml_file(tmp_path):
    config_file = tmp_path / "config.yaml"
    config_file.write_text("hosts:\n  - 127.0.0.1\n", encoding="utf-8")

    config_loader.set_config_file(config_file)

    assert config_loader.load_config() == {"hosts": ["127.0.0.1"]}


def test_load_config_rejects_empty_file(tmp_path):
    config_file = tmp_path / "empty.yaml"
    config_file.write_text("", encoding="utf-8")

    config_loader.set_config_file(config_file)

    with pytest.raises(ValueError, match="empty or has invalid format"):
        config_loader.load_config()
