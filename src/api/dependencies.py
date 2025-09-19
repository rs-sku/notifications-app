from typing import Annotated, AsyncGenerator

from fastapi import Depends
from redis import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.clients import RedisClient
from src.db.db_conf import DbSession
from src.db.repository import Repository
from src.services import NotificationService
from src.settings import Settings
from src.transports import EmailTransport, SmsTransport, TgTransport


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with DbSession() as session:
        yield session


def get_repository(session: AsyncSession = Depends(get_session)) -> Repository:
    return Repository(session)


def get_email_transport() -> EmailTransport:
    return EmailTransport(
        "!Notification!",
        Settings.SMTP_HOST,
        Settings.SMTP_PORT,
        Settings.SENDER_EMAIL,
        Settings.SENDER_PASSWORD,
    )


def get_tg_transport() -> TgTransport:
    return TgTransport(Settings.SESSION_PATH, Settings.TG_API_ID, Settings.TG_API_HASH)


def get_sms_transport() -> SmsTransport:
    return SmsTransport(Settings.SMS_API_URL, Settings.SMS_API_ID)


def get_redis_client() -> RedisClient:
    return RedisClient(
        Redis(
            Settings.REDIS_HOST,
            Settings.REDIS_PORT,
            Settings.REDIS_DB,
            decode_responses=True,
        )
    )


def get_service(
    email_tr: EmailTransport = Depends(get_email_transport),
    tg_tr: TgTransport = Depends(get_tg_transport),
    sms_tr: SmsTransport = Depends(get_sms_transport),
    redis_cl: RedisClient = Depends(get_redis_client),
    repo: Repository = Depends(get_repository),
) -> NotificationService:
    return NotificationService([email_tr, tg_tr, sms_tr], repo, redis_cl)


ServiceDep = Annotated[NotificationService, Depends(get_service)]
