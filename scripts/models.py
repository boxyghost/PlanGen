from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping


@dataclass(slots=True)
class Palette:
    name: str
    primary: str
    secondary: str
    accent: str
    neutral: str | None = None


@dataclass(slots=True)
class PlannerSection:
    name: str
    description: str
    prompts: list[str]
    generated_content: list[str] | None = None


@dataclass(slots=True)
class PlannerSpec:
    theme: str
    palette: Palette
    sections: list[PlannerSection]
    affirmations: list[str]
    quotes: list[str]
    seo_keywords: list[str]
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass(slots=True)
class ExportBundle:
    pdf_path: Path
    page_paths: list[Path]
    mockup_paths: list[Path]
    preview_paths: list[Path] = field(default_factory=list)


@dataclass(slots=True)
class EtsyListingDraft:
    title: str
    description: str
    price: float
    quantity: int
    tags: list[str]
    who_made: str = 'i_did'
    when_made: str = '2020_2024'
    taxonomy_id: int = 1114
    materials: list[str] | None = None
    image_paths: list[Path] = field(default_factory=list)
    file_paths: list[Path] = field(default_factory=list)
    additional_fields: Mapping[str, Any] | None = None
