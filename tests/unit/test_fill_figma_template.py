from datetime import datetime, timezone

from scripts.fill_figma_template import render_planner_templates
from scripts.models import Palette, PlannerSection, PlannerSpec


def test_render_planner_templates_writes_svg(app_config):
    spec = PlannerSpec(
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
    svg_paths = render_planner_templates(spec, app_config)
    weekly_svg = svg_paths['Weekly Overview']
    assert weekly_svg.exists()
    content = weekly_svg.read_text(encoding='utf-8')
    assert 'Weekly Overview' in content
    assert '#F28C8C' in content
