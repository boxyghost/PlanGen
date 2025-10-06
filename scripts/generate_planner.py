from __future__ import annotations

import argparse
import logging

from .config import AppConfig, ensure_directories
from .generate_spec import build_planner_spec
from .fill_figma_template import ensure_templates_exist, render_planner_templates
from .export_pdf import export_planner_pdf
from .generate_mockup import generate_mockups
from .logging_utils import configure_logging
from .models import EtsyListingDraft, ExportBundle, PlannerSpec
from .upload_to_etsy import EtsyListingClient

logger = logging.getLogger(__name__)


def main() -> None:
    args = _parse_args()
    config = AppConfig.from_env()
    ensure_directories(config)
    configure_logging(config)

    sections = args.pages or []
    if not sections:
        from .data_loader import load_default_sections

        sections = load_default_sections()
    logger.info('Generating planner for theme=%s sections=%s', args.theme, sections)

    ensure_templates_exist(sections, config)
    spec = build_planner_spec(args.theme, sections, config)
    svg_paths = render_planner_templates(spec, config)
    bundle = export_planner_pdf(spec, svg_paths, config)
    bundle.mockup_paths = generate_mockups(bundle, spec, config)

    if args.skip_etsy:
        logger.info('Skipping Etsy upload as requested.')
        return

    if config.etsy_api_key and config.etsy_access_token and config.etsy_shop_id:
        draft = _compose_listing(spec, bundle)
        client = EtsyListingClient(config)
        try:
            listing = client.create_draft(draft)
            logger.info('Etsy draft listing created: %s', listing.get('listing_id'))
        finally:
            client.close()
    else:
        logger.warning('Etsy credentials missing; skipping listing upload.')


def _compose_listing(spec: PlannerSpec, bundle: ExportBundle) -> EtsyListingDraft:
    title = f"{spec.theme.title()} Printable Planner"
    sections_text = ', '.join(section.name for section in spec.sections)
    description_lines = [
        'Instant digital download planner PDF.',
        f'Theme inspiration: {spec.theme}.',
        f'Included sections: {sections_text}.',
        'Affirmations and quotes tailored to the theme.',
        'Print at home or use with annotation apps.',
    ]
    description = '\n'.join(description_lines)
    tags = spec.seo_keywords or [section.name.replace(' ', '-') for section in spec.sections][:13]
    return EtsyListingDraft(
        title=title[:130],
        description=description,
        price=8.5,
        quantity=999,
        tags=tags,
        image_paths=bundle.mockup_paths,
        file_paths=[bundle.pdf_path],
    )


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description='Generate a themed planner and optional Etsy listing.')
    parser.add_argument('--theme', required=True, help='Theme name that maps to a palette JSON file.')
    parser.add_argument('--pages', nargs='*', help='Sections to include (defaults to content default list).')
    parser.add_argument('--skip-etsy', action='store_true', help='Skip Etsy draft creation step.')
    return parser.parse_args()


if __name__ == '__main__':
    main()
