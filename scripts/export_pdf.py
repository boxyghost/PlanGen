from __future__ import annotations

import logging
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .combine_pages import combine_pdfs
from .config import AppConfig
from .models import ExportBundle, PlannerSection, PlannerSpec
from .utils.text import slugify

logger = logging.getLogger(__name__)

CANVAS_SIZE = (1654, 2339)  # A4 portrait at ~150 DPI
MARGIN = 120
TEXT_COLOR = '#2d2d2d'

try:  # pragma: no cover - optional dependency path
    import cairosvg  # type: ignore
except (ImportError, OSError):  # pragma: no cover - fallback handled below
    cairosvg = None


def export_planner_pdf(spec: PlannerSpec, svg_paths: dict[str, Path], config: AppConfig) -> ExportBundle:
    pdf_page_paths: list[Path] = []
    preview_paths: list[Path] = []

    for index, section in enumerate(spec.sections, start=1):
        svg_path = svg_paths.get(section.name)
        pdf_path = config.planners_dir / f"{slugify(spec.theme)}_{slugify(section.name)}.pdf"
        preview_png_path = config.planners_dir / f"{slugify(spec.theme)}_{slugify(section.name)}.png"

        preview_png_path.parent.mkdir(parents=True, exist_ok=True)

        rendered_with_cairo = False
        if svg_path and svg_path.exists() and cairosvg:
            logger.debug('Converting %s to %s using CairoSVG', svg_path, pdf_path)
            svg_content = svg_path.read_text(encoding='utf-8')
            try:
                bytestring = svg_content.encode('utf-8')
                pdf_bytes = cairosvg.svg2pdf(bytestring=bytestring)
                png_bytes = cairosvg.svg2png(bytestring=bytestring)
            except (OSError, ValueError) as exc:  # pragma: no cover
                logger.warning('Cairo conversion failed (%s); generating Pillow layout instead.', exc)
            else:
                pdf_path.write_bytes(pdf_bytes)
                preview_png_path.write_bytes(png_bytes)
                rendered_with_cairo = True
        if not rendered_with_cairo:
            logger.info('Rendering section %s with Pillow layout renderer.', section.name)
            _render_section_with_pillow(section, spec, pdf_path, preview_png_path)

        pdf_page_paths.append(pdf_path)
        preview_paths.append(preview_png_path)

    merged_pdf_path = config.planners_dir / f"{slugify(spec.theme)}_planner.pdf"
    combine_pdfs(pdf_page_paths, merged_pdf_path)
    logger.info('Merged planner PDF created at %s', merged_pdf_path)
    return ExportBundle(pdf_path=merged_pdf_path, page_paths=pdf_page_paths, mockup_paths=[], preview_paths=preview_paths)


def _render_section_with_pillow(
    section: PlannerSection,
    spec: PlannerSpec,
    pdf_path: Path,
    preview_png_path: Path,
) -> None:
    image = Image.new('RGB', CANVAS_SIZE, color=spec.palette.neutral or '#ffffff')
    draw = ImageDraw.Draw(image)

    fonts = _load_fonts()
    title_font = fonts['title']
    subtitle_font = fonts['subtitle']
    body_font = fonts['body']
    bullet_font = fonts['bullet']

    # Title block
    draw.rectangle(
        [MARGIN, MARGIN, CANVAS_SIZE[0] - MARGIN, MARGIN + 180],
        fill=spec.palette.primary,
        outline=None,
    )
    draw.text((MARGIN + 20, MARGIN + 40), section.name, font=title_font, fill='#ffffff')
    draw.text((MARGIN + 20, MARGIN + 120), f"{spec.theme.title()} Theme", font=subtitle_font, fill=spec.palette.neutral or '#ffffff')

    # Description and bullet content
    top_offset = MARGIN + 220
    draw.text((MARGIN, top_offset), section.description, font=body_font, fill=TEXT_COLOR)
    content_start = top_offset + 80
    for idx, line in enumerate(section.generated_content or []):
        y = content_start + idx * 60
        draw.text((MARGIN + 20, y), f"\u2022 {line}", font=bullet_font, fill=TEXT_COLOR)

    # Sidebar with palette
    sidebar_left = CANVAS_SIZE[0] - MARGIN - 260
    draw.rectangle([sidebar_left, MARGIN, sidebar_left + 240, CANVAS_SIZE[1] - MARGIN], outline=spec.palette.accent, width=4)
    draw.text((sidebar_left + 40, MARGIN + 40), 'Palette', font=subtitle_font, fill=TEXT_COLOR)
    swatches = [spec.palette.primary, spec.palette.secondary, spec.palette.accent]
    if spec.palette.neutral:
        swatches.append(spec.palette.neutral)
    for idx, color in enumerate(swatches):
        swatch_top = MARGIN + 120 + idx * 120
        draw.rectangle([sidebar_left + 40, swatch_top, sidebar_left + 200, swatch_top + 80], fill=color, outline='#ffffff')

    # Affirmations & quotes footer
    footer_top = CANVAS_SIZE[1] - 520
    draw.rectangle([MARGIN, footer_top - 20, sidebar_left - 20, footer_top + 360], outline=spec.palette.secondary, width=3)

    draw.text((MARGIN + 20, footer_top), 'Affirmations', font=subtitle_font, fill=TEXT_COLOR)
    for idx, affirmation in enumerate(spec.affirmations[:3]):
        y = footer_top + 70 + idx * 50
        draw.text((MARGIN + 40, y), f"- {affirmation}", font=bullet_font, fill=TEXT_COLOR)

    quotes_top = footer_top + 220
    draw.text((MARGIN + 20, quotes_top), 'Quotes', font=subtitle_font, fill=TEXT_COLOR)
    for idx, quote in enumerate(spec.quotes[:2]):
        y = quotes_top + 70 + idx * 60
        draw.multiline_text((MARGIN + 40, y), f'"{quote}"', font=body_font, fill=TEXT_COLOR, spacing=6)

    preview_png_path.parent.mkdir(parents=True, exist_ok=True)
    image.save(preview_png_path, format='PNG')
    image.save(pdf_path, format='PDF')


def _load_fonts() -> dict[str, ImageFont.FreeTypeFont | ImageFont.ImageFont]:
    font_dir = Path('templates/fonts')
    font_map = {
        'title': ('OpenSans-Bold.ttf', 72),
        'subtitle': ('OpenSans-SemiBold.ttf', 48),
        'body': ('OpenSans-Regular.ttf', 38),
        'bullet': ('OpenSans-Regular.ttf', 32),
    }

    fonts: dict[str, ImageFont.FreeTypeFont | ImageFont.ImageFont] = {}
    for key, (filename, size) in font_map.items():
        font_path = font_dir / filename
        if font_path.exists():
            fonts[key] = ImageFont.truetype(str(font_path), size)
        else:
            fonts[key] = ImageFont.load_default()
    return fonts
