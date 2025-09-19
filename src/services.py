import asyncio
import logging

from src.clients import RedisClient
from src.db.repository import Repository
from src.transports import BaseTransport

logger = logging.getLogger(__name__)


class NotificationService:
    def __init__(
        self,
        transports: list[BaseTransport],
        repo: Repository,
        redis_client: RedisClient,
    ) -> None:
        self.repo = repo
        self._transports = transports
        self._redis_client = redis_client

    async def notify(self, user_id: str, msg: str) -> None:
        user = await self.repo.get_user(user_id)
        for transport in self._transports:
            try:
                await transport.send(user, msg)
                return
            except Exception as e:
                logger.error(
                    f"Error while sending by {transport} to user {user_id}, {e}"
                )
        self._redis_client.save(user_id, msg)
        asyncio.create_task(self.notify_retry())

    async def notify_retry(self) -> None:
        await asyncio.sleep(60)
        for user_id, msg in self._redis_client.get_all():
            logger.info(f"Retrying {user_id=}, {msg=}")
            await self.notify(user_id, msg)
