from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from pydantic import BaseModel, ConfigDict, Field


load_dotenv()


class AppConfig(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    openai_api_key: str | None = Field(default=None, alias='OPENAI_API_KEY')
    openai_requests_per_minute: int | None = Field(default=None, alias='OPENAI_REQUESTS_PER_MINUTE')
    figma_token: str | None = Field(default=None, alias='FIGMA_TOKEN')
    figma_file_key: str | None = Field(default=None, alias='FIGMA_FILE_KEY')
    etsy_api_key: str | None = Field(default=None, alias='ETSY_API_KEY')
    etsy_api_secret: str | None = Field(default=None, alias='ETSY_API_SECRET')
    etsy_redirect_uri: str | None = Field(default=None, alias='ETSY_REDIRECT_URI')
    etsy_shop_id: str | None = Field(default=None, alias='ETSY_SHOP_ID')
    etsy_access_token: str | None = Field(default=None, alias='ETSY_ACCESS_TOKEN')
    smartmockups_api_key: str | None = Field(default=None, alias='SMARTMOCKUPS_API_KEY')
    mockup_template_id: str | None = Field(default=None, alias='MOCKUP_TEMPLATE_ID')
    log_level: str = Field(default='INFO', alias='LOG_LEVEL')
    output_dir: Path = Field(default=Path('output'))
    planners_dir: Path = Field(default=Path('output/planners'))
    mockups_dir: Path = Field(default=Path('output/mockups'))
    logs_dir: Path = Field(default=Path('logs'))

    @classmethod
    def from_env(cls, extra: dict[str, Any] | None = None) -> 'AppConfig':
        data = {**os.environ}
        if extra:
            data.update({k: str(v) for k, v in extra.items()})
        return cls.model_validate(data)


def ensure_directories(config: AppConfig) -> None:
    config.output_dir.mkdir(parents=True, exist_ok=True)
    config.planners_dir.mkdir(parents=True, exist_ok=True)
    config.mockups_dir.mkdir(parents=True, exist_ok=True)
    config.logs_dir.mkdir(parents=True, exist_ok=True)
