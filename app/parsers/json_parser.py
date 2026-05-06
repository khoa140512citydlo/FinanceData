from __future__ import annotations

from typing import Any


class JsonParser:
    @staticmethod
    def get_path(payload: dict[str, Any], path: list[str], default=None):
        value: Any = payload
        for key in path:
            if not isinstance(value, dict) or key not in value:
                return default
            value = value[key]
        return value
