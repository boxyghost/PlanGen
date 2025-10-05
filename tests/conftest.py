import pytest

from scripts.config import AppConfig, ensure_directories


@pytest.fixture()
def app_config(tmp_path) -> AppConfig:
    config = AppConfig.model_validate(
        {
            'LOG_LEVEL': 'DEBUG',
            'output_dir': tmp_path / 'output',
            'planners_dir': tmp_path / 'output' / 'planners',
            'mockups_dir': tmp_path / 'output' / 'mockups',
            'logs_dir': tmp_path / 'logs',
        }
    )
    ensure_directories(config)
    return config
