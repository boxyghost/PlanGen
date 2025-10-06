from __future__ import annotations

import logging
from pathlib import Path
from typing import Iterable

from jinja2 import Environment, FileSystemLoader, select_autoescape

from .config import AppConfig
from .models import PlannerSection, PlannerSpec
from .services.figma_service import FigmaTemplateClient
from .utils.text import slugify

logger = logging.getLogger(__name__)

TEMPLATE_EXTENSIONS = ('.svg.jinja', '.svg')
REMOTE_TEMPLATE_SUBDIR = 'remote'
REMOTE_TEMPLATE_DIR = Path('templates') / REMOTE_TEMPLATE_SUBDIR

def render_planner_templates(spec: PlannerSpec, config: AppConfig) -> dict[str, Path]:
    env = Environment(
        loader=FileSystemLoader(str(Path('templates'))),
        autoescape=select_autoescape(enabled_extensions=('svg', 'jinja')),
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
    template_root = Path('templates')
    base_name = slugify(section.name)
    for extension in TEMPLATE_EXTENSIONS:
        candidate = f'{base_name}{extension}'
        if (template_root / candidate).exists():
            return candidate
    remote_candidate = REMOTE_TEMPLATE_DIR / f'{base_name}.svg'
    if remote_candidate.exists():
        return str(Path(REMOTE_TEMPLATE_SUBDIR) / remote_candidate.name)
    return 'base.svg.jinja'


def list_available_templates() -> list[str]:
    available: list[str] = []
    for path in Path('templates').glob('*'):
        suffix_combo = ''.join(path.suffixes)
        if suffix_combo in {'.svg.jinja', '.svg'}:
            available.append(path.name)
    return sorted(available)


def ensure_templates_exist(section_names: Iterable[str], config: AppConfig | None = None) -> None:
    missing: list[tuple[str, str]] = []
    for name in section_names:
        slug = slugify(name)
        if _template_exists(slug):
            continue
        missing.append((name, slug))

    if missing and config and config.figma_token and config.figma_file_key:
        logger.info('Fetching %s from Figma', ', '.join(name for name, _ in missing))
        try:
            client = FigmaTemplateClient(config.figma_token, config.figma_file_key)
            fetched = client.fetch_svgs(name for name, _ in missing)
        except Exception as exc:  # noqa: BLE001
            logger.warning('Failed to fetch templates from Figma: %s', exc)
        else:
            REMOTE_TEMPLATE_DIR.mkdir(parents=True, exist_ok=True)
            for slug, svg_text in fetched.items():
                path = REMOTE_TEMPLATE_DIR / f'{slug}.svg'
                path.write_text(svg_text, encoding='utf-8')
            missing = [item for item in missing if not _template_exists(item[1])]
        finally:
            if 'client' in locals():
                client.close()

    unresolved = [name for name, slug in missing if not _template_exists(slug)]
    if unresolved:
        raise FileNotFoundError('Templates missing for sections: ' + ', '.join(unresolved))


def _template_exists(slug: str) -> bool:
    template_root = Path('templates')
    for extension in TEMPLATE_EXTENSIONS:
        if (template_root / f'{slug}{extension}').exists():
            return True
    if (REMOTE_TEMPLATE_DIR / f'{slug}.svg').exists():
        return True
    return False
