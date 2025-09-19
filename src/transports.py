import logging
import smtplib
from abc import ABC, abstractmethod
from email.message import EmailMessage

import httpx
from telethon import TelegramClient

from src.db.models import User

logger = logging.getLogger(__name__)


class BaseTransport(ABC):
    @abstractmethod
    async def send(self, user: User, msg: str) -> None:
        pass


class EmailTransport(BaseTransport):
    def __init__(
        self,
        subject: str,
        host: str,
        port: int,
        sender_email: str,
        sender_password: str,
    ) -> None:
        self._subject = subject
        self._host = host
        self._port = port
        self._sender_email = sender_email
        self._sender_password = sender_password

    async def send(self, user: User, msg: str) -> None:
        email_msg = EmailMessage()
        email_msg.set_content(msg)
        email_msg["Subject"] = self._subject
        email_msg["To"] = user.email

        with smtplib.SMTP(self._host, self._port) as server:
            server.starttls()
            server.login(self._sender_email, self._sender_password)
            server.send_message(email_msg)
            logger.info(f"{user.id} notified by email")


class TgTransport(BaseTransport):
    def __init__(self, session_path: str, api_id: str, api_hash: str) -> None:
        self._session_path = session_path
        self._api_id = api_id
        self._api_hash = api_hash

    async def send(self, user: User, msg: str) -> None:
        client = TelegramClient(self._session_path, self._api_id, self._api_hash)
        await client.start()
        await client.send_message(f"+{user.phone}", msg)
        logger.info(f"{user.id} notified by tg")
        await client.disconnect()


class SmsTransport(BaseTransport):
    def __init__(self, url: str, api_id: str) -> None:
        self._url = url
        self._api_id = api_id

    async def send(self, user: User, msg: str) -> None:
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                self._url, params={"api_id": self._api_id, "to": user.phone, "msg": msg}
            )
            logger.info(f"{user.id} notified by sms, {resp.status_code=}")
