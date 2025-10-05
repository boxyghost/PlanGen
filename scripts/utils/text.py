from __future__ import annotations

import re

_SLUG_PATTERN = re.compile(r'[^a-z0-9]+')


def slugify(value: str) -> str:
    value = value.strip().lower()
    value = _SLUG_PATTERN.sub('_', value)
    return value.strip('_')
