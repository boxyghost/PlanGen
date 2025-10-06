from __future__ import annotations

import logging
import time
from typing import Any, Iterable

from openai import OpenAI

from ..models import PlannerSection, PlannerSpec, Palette

logger = logging.getLogger(__name__)


class OpenAIPlannerClient:
    def __init__(self, api_key: str, max_requests_per_minute: int | None = None) -> None:
        if not api_key:
            raise ValueError('OPENAI_API_KEY is required to generate planner content.')
        self._client = OpenAI(api_key=api_key)
        if max_requests_per_minute is None:
            max_requests_per_minute = 3
        self._min_interval = 0.0
        if max_requests_per_minute and max_requests_per_minute > 0:
            self._min_interval = 60.0 / float(max_requests_per_minute)
        self._last_request_ts: float | None = None

    def generate_sections(
        self,
        theme: str,
        palette: Palette,
        base_sections: Iterable[PlannerSection],
        word_count: int = 80,
    ) -> list[PlannerSection]:
        generated_sections: list[PlannerSection] = []
        for section in base_sections:
            prompt = self._build_section_prompt(theme, palette, section, word_count)
            logger.debug('Requesting OpenAI content for section %s', section.name)
            self._respect_rate_limit()
            try:
                response = self._client.chat.completions.create(
                    model='gpt-4o-mini',
                    messages=[
                        {"role": "system", "content": "You are an assistant that writes warm, encouraging planner copy."},
                        {"role": "user", "content": prompt},
                    ],
                    temperature=0.7,
                    max_tokens=400,
                )
            finally:
                self._mark_request()
            content = response.choices[0].message.content if response.choices else ''
            generated_sections.append(
                PlannerSection(
                    name=section.name,
                    description=section.description,
                    prompts=section.prompts,
                    generated_content=self._split_lines(content),
                )
            )
        return generated_sections

    def generate_affirmations(self, theme: str, count: int = 5) -> list[str]:
        prompt = (
            f'Create {count} short, theme-aligned affirmations for a printable planner. '
            f'Theme: {theme}. Keep each under 12 words.'
        )
        self._respect_rate_limit()
        try:
            response = self._client.chat.completions.create(
                model='gpt-4o-mini',
                messages=[
                    {"role": "system", "content": "You craft uplifting affirmations."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.8,
                max_tokens=200,
            )
        finally:
            self._mark_request()
        content = response.choices[0].message.content if response.choices else ''
        return self._split_lines(content)

    def generate_quotes(self, theme: str, count: int = 3) -> list[str]:
        prompt = (
            f'Provide {count} concise motivational quotes that align with the {theme} planner theme. '
            'Return author attributions when possible.'
        )
        self._respect_rate_limit()
        try:
            response = self._client.chat.completions.create(
                model='gpt-4o-mini',
                messages=[
                    {"role": "system", "content": "You are a helpful assistant."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.6,
                max_tokens=200,
            )
        finally:
            self._mark_request()
        content = response.choices[0].message.content if response.choices else ''
        return self._split_lines(content)

    def generate_listing_copy(self, spec: PlannerSpec) -> dict[str, Any]:
        section_names = ', '.join(section.name for section in spec.sections)
        prompt = (
            'Write an Etsy listing title (max 130 chars), description, and 13 SEO tags for a planner. '
            f'Theme: {spec.theme}. Palette: {spec.palette.name} with primary {spec.palette.primary}. '
            f'Sections: {section_names}. '
            'Highlight PDF download, printable use, and target productivity seekers.'
        )
        self._respect_rate_limit()
        try:
            response = self._client.chat.completions.create(
                model='gpt-4o-mini',
                messages=[
                    {"role": "system", "content": "You write Etsy listings that convert."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.7,
                max_tokens=500,
            )
        finally:
            self._mark_request()
        content = response.choices[0].message.content if response.choices else ''
        return self._parse_listing_copy(content)

    def _respect_rate_limit(self) -> None:
        if self._min_interval <= 0:
            return
        if self._last_request_ts is None:
            return
        elapsed = time.monotonic() - self._last_request_ts
        wait_time = self._min_interval - elapsed
        if wait_time > 0:
            logger.debug('Sleeping %.2fs to respect OpenAI rate limit', wait_time)
            time.sleep(wait_time)

    def _mark_request(self) -> None:
        self._last_request_ts = time.monotonic()

    @staticmethod
    def _build_section_prompt(theme: str, palette: Palette, section: PlannerSection, word_count: int) -> str:
        prompts = '; '.join(section.prompts)
        return (
            f"Write bullet content for a planner section titled '{section.name}'. "
            f"Theme: {theme}. Palette colors: primary {palette.primary}, secondary {palette.secondary}, accent {palette.accent}. "
            f"Description: {section.description}. Use no more than {word_count} words total. "
            f"Incorporate the following prompts when relevant: {prompts}."
        )

    @staticmethod
    def _split_lines(text: str) -> list[str]:
        if not text:
            return []
        items = [line.strip(' -\t') for line in text.splitlines() if line.strip()]
        return [item for item in items if item]

    @staticmethod
    def _parse_listing_copy(content: str) -> dict[str, Any]:
        title = ''
        description_lines: list[str] = []
        tags: list[str] = []
        for line in content.splitlines():
            stripped = line.strip()
            if not stripped:
                continue
            lowered = stripped.lower()
            if lowered.startswith('title:'):
                title = stripped.split(':', 1)[1].strip()
            elif lowered.startswith('tags:'):
                tag_line = stripped.split(':', 1)[1]
                tags = [tag.strip() for tag in tag_line.split(',') if tag.strip()]
            else:
                description_lines.append(stripped)
        description = '\n'.join(description_lines).strip()
        return {'title': title, 'description': description, 'tags': tags}
