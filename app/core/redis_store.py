import json
from typing import Any

try:
    import redis
except Exception:  # pragma: no cover
    redis = None

from app.core.config import settings


class RedisStore:
    def __init__(self) -> None:
        self._fallback: dict[str, Any] = {}
        if redis is not None:
            try:
                self._client = redis.from_url(settings.redis_url, decode_responses=True)
                self._client.ping()
            except Exception:
                self._client = None
        else:
            self._client = None

    def set(self, key: str, value: str) -> None:
        if self._client is not None:
            self._client.set(key, value)
        else:
            self._fallback[key] = value

    def get(self, key: str) -> str | None:
        if self._client is not None:
            return self._client.get(key)
        return self._fallback.get(key)

    def set_json(self, key: str, value: dict[str, Any]) -> None:
        self.set(key, json.dumps(value))

    def get_json(self, key: str) -> dict[str, Any] | None:
        raw = self.get(key)
        if raw is None:
            return None
        return json.loads(raw)


redis_store = RedisStore()
