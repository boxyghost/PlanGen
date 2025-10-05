from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import httpx

from .config import AppConfig
from .models import EtsyListingDraft

logger = logging.getLogger(__name__)

ETSY_API_BASE = 'https://openapi.etsy.com/v3/application'


class EtsyListingClient:
    def __init__(self, config: AppConfig) -> None:
        if not config.etsy_shop_id:
            raise ValueError('ETSY_SHOP_ID is required to upload listings.')
        if not config.etsy_api_key:
            raise ValueError('ETSY_API_KEY is required to upload listings.')
        if not config.etsy_access_token:
            raise ValueError('ETSY_ACCESS_TOKEN is required to upload listings.')
        self.shop_id = config.etsy_shop_id
        self._client = httpx.Client(
            base_url=ETSY_API_BASE,
            headers={
                'x-api-key': config.etsy_api_key,
                'Authorization': f'Bearer {config.etsy_access_token}',
            },
            timeout=30.0,
        )

    def create_draft(self, draft: EtsyListingDraft) -> dict[str, Any]:
        payload = {
            'type': 'download',
            'title': draft.title,
            'description': draft.description,
            'price': draft.price,
            'quantity': draft.quantity,
            'who_made': draft.who_made,
            'when_made': draft.when_made,
            'taxonomy_id': draft.taxonomy_id,
            'tags': draft.tags,
            'materials': draft.materials or [],
        }
        if draft.additional_fields:
            payload.update(draft.additional_fields)
        logger.info('Creating Etsy draft listing for %s', draft.title)
        response = self._client.post(
            f'/shops/{self.shop_id}/listings',
            json=payload,
        )
        response.raise_for_status()
        listing = response.json()
        listing_id = listing['listing_id']
        logger.debug('Draft listing created with ID %s', listing_id)
        for file_path in draft.file_paths:
            self.upload_digital_file(listing_id, file_path)
        for index, image_path in enumerate(draft.image_paths, start=1):
            self.upload_image(listing_id, image_path, rank=index)
        return listing

    def upload_digital_file(self, listing_id: int | str, file_path: Path) -> None:
        logger.debug('Uploading digital file %s to listing %s', file_path, listing_id)
        with open(file_path, 'rb') as file_handle:
            files = {'file': (file_path.name, file_handle, 'application/pdf')}
            response = self._client.post(
                f'/shops/{self.shop_id}/listings/{listing_id}/files',
                files=files,
            )
        response.raise_for_status()

    def upload_image(self, listing_id: int | str, image_path: Path, rank: int = 1) -> None:
        logger.debug('Uploading preview image %s to listing %s', image_path, listing_id)
        with open(image_path, 'rb') as file_handle:
            files = {'image': (image_path.name, file_handle, 'image/png')}
            data = {'rank': str(rank)}
            response = self._client.post(
                f'/shops/{self.shop_id}/listings/{listing_id}/images',
                data=data,
                files=files,
            )
        response.raise_for_status()

    def close(self) -> None:
        self._client.close()
