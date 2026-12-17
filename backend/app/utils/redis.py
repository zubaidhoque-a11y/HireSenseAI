import logging
from typing import Optional

import redis

from app.core.config import settings

logger = logging.getLogger(__name__)


class RedisManager:
    def __init__(self) -> None:
        self._client: Optional[redis.Redis] = None

    def connect(self) -> None:
        if self._client is not None:
            return
        self._client = redis.Redis.from_url(
            settings.REDIS_URL,
            decode_responses=True,
            socket_connect_timeout=5,
            socket_timeout=5,
            health_check_interval=30,
        )

    def get_client(self) -> redis.Redis:
        if self._client is None:
            self.connect()
        return self._client

    def health_check(self) -> bool:
        try:
            client = self.get_client()
            return client.ping()
        except Exception as exc:
            logger.warning("Redis health check failed: %s", exc)
            return False

    def close(self) -> None:
        if self._client is not None:
            try:
                self._client.close()
            except Exception as exc:
                logger.warning("Error closing Redis connection: %s", exc)
            self._client = None

    def set(self, key: str, value: str, ex: Optional[int] = None) -> bool:
        try:
            return self.get_client().set(key, value, ex=ex)
        except Exception as exc:
            logger.warning("Redis SET failed: %s", exc)
            return False

    def get(self, key: str) -> Optional[str]:
        try:
            return self.get_client().get(key)
        except Exception as exc:
            logger.warning("Redis GET failed: %s", exc)
            return None

    def delete(self, key: str) -> bool:
        try:
            return bool(self.get_client().delete(key))
        except Exception as exc:
            logger.warning("Redis DELETE failed: %s", exc)
            return False


redis_manager = RedisManager()
