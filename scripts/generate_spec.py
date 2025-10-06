from __future__ import annotations

import json
import logging
import random
import sys
from argparse import ArgumentParser
from typing import Iterable

from .config import AppConfig
from .data_loader import (
    load_affirmation_bank,
    load_palette,
    load_quotes_bank,
    load_sections,
)
from .models import PlannerSection, PlannerSpec
from .services.openai_service import OpenAIPlannerClient

logger = logging.getLogger(__name__)


def build_planner_spec(theme: str, section_keys: Iterable[str], config: AppConfig) -> PlannerSpec:
    palette = load_palette(theme)
    base_sections = load_sections(list(section_keys))

    if config.openai_api_key:
        logger.info('Generating planner content with OpenAI for theme %s', theme)
        client = OpenAIPlannerClient(
            api_key=config.openai_api_key,
            max_requests_per_minute=config.openai_requests_per_minute,
        )
        generated_sections = client.generate_sections(theme, palette, base_sections)
        affirmations = client.generate_affirmations(theme)
        quotes = client.generate_quotes(theme)
        listing = client.generate_listing_copy(
            PlannerSpec(
                theme=theme,
                palette=palette,
                sections=generated_sections,
                affirmations=affirmations,
                quotes=quotes,
                seo_keywords=[],
            )
        )
        seo_keywords = listing.get('tags', [])
    else:
        logger.warning('OPENAI_API_KEY not set. Falling back to static content bank.')
        generated_sections = _fallback_sections(base_sections)
        affirmations = _sample_from_bank(load_affirmation_bank(), 5)
        quotes = _sample_from_bank(load_quotes_bank(), 3)
        seo_keywords = [section.name.lower() for section in generated_sections][:13]

    return PlannerSpec(
        theme=theme,
        palette=palette,
        sections=generated_sections,
        affirmations=affirmations,
        quotes=quotes,
        seo_keywords=seo_keywords,
    )


def _fallback_sections(sections: Iterable[PlannerSection]) -> list[PlannerSection]:
    fallback_sections: list[PlannerSection] = []
    for section in sections:
        bullets = [f'- {prompt.title()}' for prompt in section.prompts]
        fallback_sections.append(
            PlannerSection(
                name=section.name,
                description=section.description,
                prompts=section.prompts,
                generated_content=bullets,
            )
        )
    return fallback_sections


def _sample_from_bank(items: list[str], count: int) -> list[str]:
    if not items:
        return []
    if len(items) <= count:
        return items
    return random.sample(items, count)


def main(argv: list[str] | None = None) -> int:
    parser = ArgumentParser(description='Inspect planner specification generation.')
    parser.add_argument('--theme', default='boho', help='Theme to load from themes/<theme>.json')
    parser.add_argument('--sections', nargs='*', help='Section keys to include (default uses content defaults).')
    args = parser.parse_args(argv)

    config = AppConfig.from_env()
    section_keys = args.sections
    if not section_keys:
        from .data_loader import load_default_sections

        section_keys = load_default_sections()

    spec = build_planner_spec(args.theme, section_keys, config)
    print(json.dumps(_spec_to_dict(spec), indent=2))
    return 0


def _spec_to_dict(spec: PlannerSpec) -> dict[str, object]:
    return {
        'theme': spec.theme,
        'palette': spec.palette.__dict__,
        'sections': [
            {
                'name': section.name,
                'description': section.description,
                'prompts': section.prompts,
                'generated_content': section.generated_content,
            }
            for section in spec.sections
        ],
        'affirmations': spec.affirmations,
        'quotes': spec.quotes,
        'seo_keywords': spec.seo_keywords,
        'created_at': spec.created_at.isoformat(),
    }


if __name__ == '__main__':
    sys.exit(main())
