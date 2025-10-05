from scripts.utils.text import slugify


def test_slugify_basic():
    assert slugify('Weekly Overview') == 'weekly_overview'
    assert slugify('  Goals & Wins ') == 'goals_wins'
