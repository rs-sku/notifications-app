import json
import logging
import uuid

from redis import Redis

logger = logging.getLogger(__name__)


class RedisClient:
    def __init__(self, redis: Redis) -> None:
        self._redis = redis

    def save(self, user_id: int, msg: str) -> None:
        key = f"msg:{uuid.uuid4()}"
        data = {"user_id": user_id, "msg": msg}
        self._redis.set(key, json.dumps(data), ex=3600)
        logger.info(f"Redis saved {key=}, {data=}")

    def get_all(self) -> list[tuple[str, str]]:
        keys = self._redis.keys("msg:*")
        values = self._redis.mget(*keys)
        res = []
        for value in values:
            d = json.loads(value)
            res.append((d["user_id"], d["msg"]))
        logger.info(f"Redis got {res}")
        return res
