import pytest

from scripts.config import AppConfig
from scripts.upload_to_etsy import EtsyListingClient


def test_etsy_client_requires_credentials(tmp_path):
    config = AppConfig.model_validate(
        {
            'LOG_LEVEL': 'INFO',
            'output_dir': tmp_path / 'output',
            'planners_dir': tmp_path / 'output' / 'planners',
            'mockups_dir': tmp_path / 'output' / 'mockups',
            'logs_dir': tmp_path / 'logs',
        }
    )
    with pytest.raises(ValueError):
        EtsyListingClient(config)
