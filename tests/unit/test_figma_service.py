from scripts.services.figma_service import FigmaTemplateClient


def test_fetch_svgs_matches_nodes(monkeypatch):
    client = FigmaTemplateClient('token', 'FILE')

    file_payload = {
        'document': {
            'children': [
                {'id': '1:2', 'name': 'Weekly Overview', 'children': []},
                {'id': '3:4', 'name': 'Goal Planner', 'children': []},
            ]
        }
    }

    monkeypatch.setattr(client, '_get_file_json', lambda: file_payload)
    monkeypatch.setattr(client, '_get_image_urls', lambda ids: {node_id: f'https://example.com/{node_id}.svg' for node_id in ids})
    monkeypatch.setattr(client, '_download_svg', lambda url: f'<svg data="{url}"/>')

    result = client.fetch_svgs(['Weekly Overview', 'Goal Planner'])
    client.close()

    assert result['weekly_overview'] == '<svg data="https://example.com/1:2.svg"/>'
    assert result['goal_planner'] == '<svg data="https://example.com/3:4.svg"/>'


def test_fetch_svgs_returns_empty_when_no_matches(monkeypatch):
    client = FigmaTemplateClient('token', 'FILE')
    monkeypatch.setattr(client, '_get_file_json', lambda: {'document': {'children': []}})
    result = client.fetch_svgs(['Missing Frame'])
    client.close()
    assert result == {}
