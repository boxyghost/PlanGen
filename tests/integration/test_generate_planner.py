from types import SimpleNamespace

from scripts import generate_planner


def test_generate_planner_end_to_end(monkeypatch, app_config):
    args = SimpleNamespace(theme='boho', pages=['weekly', 'goals'], skip_etsy=True)
    monkeypatch.setattr(generate_planner, '_parse_args', lambda: args)
    monkeypatch.setattr(generate_planner, 'AppConfig', SimpleNamespace(from_env=lambda: app_config))
    generate_planner.main()
    pdfs = list(app_config.planners_dir.glob('*_planner.pdf'))
    assert pdfs
    mockups = list(app_config.mockups_dir.glob('*.png'))
    assert mockups
    previews = list(app_config.planners_dir.glob('*.png'))
    assert previews
