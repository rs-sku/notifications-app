from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.schemas import UserRequestSchema
from src.db.models import User


class Repository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add_user(self, schema: UserRequestSchema) -> None:
        data = schema.model_dump()
        user = User(**data)
        self._session.add(user)
        await self._session.commit()
        await self._session.refresh(user)
        return user

    async def get_user(self, user_id: int) -> User:
        user = await self._session.get(User, user_id)
        if not user:
            raise HTTPException(404, f"User with id {user_id} not found")
        return user
