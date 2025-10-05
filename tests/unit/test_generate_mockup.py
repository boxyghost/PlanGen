from datetime import datetime, timezone

from scripts.export_pdf import export_planner_pdf
from scripts.fill_figma_template import render_planner_templates
from scripts.generate_mockup import generate_mockups
from scripts.models import Palette, PlannerSection, PlannerSpec


def _build_spec() -> PlannerSpec:
    return PlannerSpec(
        theme='boho',
        palette=Palette(
            name='Boho Sunset', primary='#F28C8C', secondary='#F2C57C', accent='#8AA29E', neutral='#F9F7F3'
        ),
        sections=[
            PlannerSection(
                name='Weekly Overview',
                description='Plan the week.',
                prompts=['focus', 'gratitude'],
                generated_content=['Focus on joy', 'Practice gratitude daily'],
            )
        ],
        affirmations=['I create space for joy.'],
        quotes=['The future depends on what you do today.'],
        seo_keywords=['planner', 'weekly'],
        created_at=datetime.now(timezone.utc),
    )


def test_generate_mockups_creates_image(app_config):
    spec = _build_spec()
    svg_paths = render_planner_templates(spec, app_config)
    bundle = export_planner_pdf(spec, svg_paths, app_config)
    mockups = generate_mockups(bundle, spec, app_config)
    assert mockups
    assert mockups[0].exists()
