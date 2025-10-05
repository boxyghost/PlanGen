from scripts.generate_spec import build_planner_spec


def test_build_planner_spec_fallback(app_config):
    spec = build_planner_spec('boho', ['weekly', 'goals'], app_config)
    assert spec.palette.name == 'Boho Sunset'
    assert len(spec.sections) == 2
    assert all(section.generated_content for section in spec.sections)
    assert spec.affirmations
    assert spec.quotes
