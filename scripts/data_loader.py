from __future__ import annotations

import json
from pathlib import Path

from .models import Palette, PlannerSection

THEMES_DIR = Path('themes')
CONTENT_FILE = Path('content/text_snippets.json')


class MissingResourceError(FileNotFoundError):
    """Raised when an expected theme or content file is missing."""


def load_palette(theme: str) -> Palette:
    theme_path = THEMES_DIR / f'{theme}.json'
    if not theme_path.exists():
        raise MissingResourceError(f'Palette file not found for theme "{theme}": {theme_path}')
    data = json.loads(theme_path.read_text(encoding='utf-8'))
    return Palette(
        name=data['name'],
        primary=data['colors']['primary'],
        secondary=data['colors']['secondary'],
        accent=data['colors']['accent'],
        neutral=data['colors'].get('neutral'),
    )


def load_sections(keys: list[str]) -> list[PlannerSection]:
    if not CONTENT_FILE.exists():
        raise MissingResourceError(f'Content file not found: {CONTENT_FILE}')
    data = json.loads(CONTENT_FILE.read_text(encoding='utf-8'))
    available = data.get('sections', {})
    sections: list[PlannerSection] = []
    for key in keys:
        if key not in available:
            raise KeyError(f'Section "{key}" not defined in content library.')
        section_data = available[key]
        sections.append(
            PlannerSection(
                name=section_data['name'],
                description=section_data['description'],
                prompts=section_data['prompts'],
            )
        )
    return sections


def load_affirmation_bank() -> list[str]:
    if not CONTENT_FILE.exists():
        raise MissingResourceError(f'Content file not found: {CONTENT_FILE}')
    data = json.loads(CONTENT_FILE.read_text(encoding='utf-8'))
    return data.get('affirmations', [])


def load_quotes_bank() -> list[str]:
    if not CONTENT_FILE.exists():
        raise MissingResourceError(f'Content file not found: {CONTENT_FILE}')
    data = json.loads(CONTENT_FILE.read_text(encoding='utf-8'))
    return data.get('quotes', [])


def load_default_sections() -> list[str]:
    if not CONTENT_FILE.exists():
        raise MissingResourceError(f'Content file not found: {CONTENT_FILE}')
    data = json.loads(CONTENT_FILE.read_text(encoding='utf-8'))
    return data.get('default_sections', [])
