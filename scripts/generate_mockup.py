from __future__ import annotations

import logging
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .config import AppConfig
from .models import ExportBundle, PlannerSpec

logger = logging.getLogger(__name__)

MOCKUP_SIZE = (2000, 1500)
PAGE_PREVIEW_SIZE = (1400, 1000)


def generate_mockups(bundle: ExportBundle, spec: PlannerSpec, config: AppConfig) -> list[Path]:
    mockup_paths: list[Path] = []
    background = _load_background()
    preview_image = _load_preview(bundle)

    canvas = background.copy()
    if preview_image:
        preview = preview_image.resize(PAGE_PREVIEW_SIZE)
        offset = ((canvas.width - preview.width) // 2, (canvas.height - preview.height) // 2)
        canvas.paste(preview, offset)

    _annotate(canvas, spec.theme)
    output_path = config.mockups_dir / f'{bundle.pdf_path.stem}_mockup.png'
    canvas.save(output_path, format='PNG')
    mockup_paths.append(output_path)
    logger.info('Mockup generated at %s', output_path)
    return mockup_paths


def _load_preview(bundle: ExportBundle) -> Image.Image:
    if bundle.preview_paths:
        preview_path = bundle.preview_paths[0]
        if preview_path.exists():
            return Image.open(preview_path).convert('RGB')
    if bundle.page_paths:
        try:
            from pdf2image import convert_from_path  # type: ignore
        except ImportError:  # pragma: no cover - fallback for missing dependency
            logger.warning('pdf2image not installed; falling back to placeholder preview.')
            return _placeholder_preview()
        try:
            images = convert_from_path(str(bundle.page_paths[0]), dpi=150, first_page=1, last_page=1)
            return images[0]
        except Exception as exc:  # noqa: BLE001
            logger.warning('Failed to convert PDF to image (%s); using placeholder preview.', exc)
    return _placeholder_preview()


def _load_background() -> Image.Image:
    mockup_template = Path('templates/mockups/base.png')
    if mockup_template.exists():
        return Image.open(mockup_template).convert('RGB')
    image = Image.new('RGB', MOCKUP_SIZE, color='#f5f5f5')
    draw = ImageDraw.Draw(image)
    draw.rectangle([80, 80, MOCKUP_SIZE[0] - 80, MOCKUP_SIZE[1] - 80], outline='#d0d0d0', width=6)
    return image


def _annotate(image: Image.Image, theme: str) -> None:
    draw = ImageDraw.Draw(image)
    font = _load_font()
    text = f'{theme.title()} Planner'
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    position = (image.width - text_width - 60, image.height - text_height - 60)
    draw.rectangle(
        [position[0] - 20, position[1] - 20, position[0] + text_width + 20, position[1] + text_height + 20],
        fill='#ffffffcc',
    )
    draw.text(position, text, fill='#555555', font=font)


def _load_font() -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    font_path = Path('templates/fonts/OpenSans-SemiBold.ttf')
    if font_path.exists():
        return ImageFont.truetype(str(font_path), 48)
    return ImageFont.load_default()


def _placeholder_preview() -> Image.Image:
    image = Image.new('RGB', PAGE_PREVIEW_SIZE, color='#ffffff')
    draw = ImageDraw.Draw(image)
    draw.rectangle([20, 20, PAGE_PREVIEW_SIZE[0] - 20, PAGE_PREVIEW_SIZE[1] - 20], outline='#e0e0e0', width=6)
    draw.line([20, 140, PAGE_PREVIEW_SIZE[0] - 20, 140], fill='#f0f0f0', width=4)
    draw.line([20, 260, PAGE_PREVIEW_SIZE[0] - 20, 260], fill='#f0f0f0', width=4)
    return image
