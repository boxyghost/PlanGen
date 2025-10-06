from __future__ import annotations

import logging
from typing import Any, Iterable

import httpx

from ..utils.text import slugify

logger = logging.getLogger(__name__)

FIGMA_API_BASE = 'https://api.figma.com/v1'


class FigmaTemplateClient:
    def __init__(self, token: str, file_key: str, timeout: float = 30.0) -> None:
        if not token:
            raise ValueError('FIGMA_TOKEN is required to download templates.')
        if not file_key:
            raise ValueError('FIGMA_FILE_KEY is required to download templates.')
        self._file_key = file_key
        self._timeout = timeout
        self._api_client = httpx.Client(
            base_url=FIGMA_API_BASE,
            headers={'X-Figma-Token': token},
            timeout=timeout,
        )

    def close(self) -> None:
        self._api_client.close()

    def fetch_svgs(self, section_names: Iterable[str]) -> dict[str, str]:
        targets = {slugify(name): name for name in section_names}
        targets = {slug: name for slug, name in targets.items() if slug}
        if not targets:
            return {}

        file_data = self._get_file_json()
        node_map = self._find_node_ids(file_data.get('document', {}), targets)
        if not node_map:
            logger.warning(
                'No matching frames found in Figma file %s for sections %s',
                self._file_key,
                ', '.join(targets.values()),
            )
            return {}

        urls = self._get_image_urls(node_map.values())
        svgs: dict[str, str] = {}
        for slug, node_id in node_map.items():
            url = urls.get(node_id)
            if not url:
                logger.warning('No SVG URL returned for node %s', node_id)
                continue
            svg_text = self._download_svg(url)
            if svg_text:
                svgs[slug] = svg_text
        return svgs

    def _get_file_json(self) -> dict[str, Any]:
        response = self._api_client.get(f'/files/{self._file_key}')
        response.raise_for_status()
        return response.json()

    def _get_image_urls(self, node_ids: Iterable[str]) -> dict[str, str]:
        ids = ','.join(node_ids)
        if not ids:
            return {}
        response = self._api_client.get(
            f'/images/{self._file_key}',
            params={'ids': ids, 'format': 'svg'},
        )
        response.raise_for_status()
        data = response.json()
        return data.get('images', {}) or {}

    def _download_svg(self, url: str) -> str:
        response = httpx.get(url, timeout=self._timeout)
        response.raise_for_status()
        return response.text

    @classmethod
    def _find_node_ids(cls, root: dict[str, Any], targets: dict[str, str]) -> dict[str, str]:
        result: dict[str, str] = {}
        cls._walk_nodes(root, targets, result)
        return result

    @classmethod
    def _walk_nodes(cls, node: dict[str, Any], targets: dict[str, str], result: dict[str, str]) -> None:
        name = node.get('name', '')
        slug = slugify(name)
        node_id = node.get('id')
        if slug in targets and node_id:
            result.setdefault(slug, node_id)
        for child in node.get('children', []) or []:
            cls._walk_nodes(child, targets, result)
