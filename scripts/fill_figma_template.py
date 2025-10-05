from __future__ import annotations

import logging
from pathlib import Path
from typing import Iterable

from jinja2 import Environment, FileSystemLoader, select_autoescape

from .config import AppConfig
from .models import PlannerSection, PlannerSpec
from .utils.text import slugify

logger = logging.getLogger(__name__)

TEMPLATE_EXTENSIONS = ('.svg.jinja', '.svg')


def render_planner_templates(spec: PlannerSpec, config: AppConfig) -> dict[str, Path]:
    env = Environment(
        loader=FileSystemLoader(str(Path('templates'))),
        autoescape=select_autoescape(enabled_extensions=('svg',)),
        trim_blocks=True,
        lstrip_blocks=True,
    )

    output_paths: dict[str, Path] = {}
    for section in spec.sections:
        template_name = _resolve_template_name(section)
        try:
            template = env.get_template(template_name)
        except Exception as exc:  # noqa: BLE001
            logger.error('Template %s not found for section %s: %s', template_name, section.name, exc)
            raise

        svg_content = template.render(
            theme=spec.theme,
            palette=spec.palette,
            section=section,
            affirmations=spec.affirmations,
            quotes=spec.quotes,
        )
        output_path = config.output_dir / 'planners' / f"{slugify(spec.theme)}_{slugify(section.name)}.svg"
        output_path.write_text(svg_content, encoding='utf-8')
        output_paths[section.name] = output_path
        logger.debug('Rendered template for section %s to %s', section.name, output_path)
    return output_paths


def _resolve_template_name(section: PlannerSection) -> str:
    base_name = slugify(section.name)
    for extension in TEMPLATE_EXTENSIONS:
        candidate = f'{base_name}{extension}'
        if (Path('templates') / candidate).exists():
            return candidate
    return 'base.svg.jinja'


def list_available_templates() -> list[str]:
    available: list[str] = []
    for path in Path('templates').glob('*'):
        suffix_combo = ''.join(path.suffixes)
        if suffix_combo in {'.svg.jinja', '.svg'}:
            available.append(path.name)
    return sorted(available)


def ensure_templates_exist(section_names: Iterable[str]) -> None:
    missing: list[str] = []
    for name in section_names:
            slug = slugify(name)
            if not any((Path('templates') / f'{slug}{ext}').exists() for ext in TEMPLATE_EXTENSIONS):
                missing.append(name)
    if missing:
        raise FileNotFoundError(
            'Templates missing for sections: ' + ', '.join(missing)
        )
