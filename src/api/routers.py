from fastapi import APIRouter

from src.api.dependencies import ServiceDep
from src.api.schemas import (
    NotificationRequestSchema,
    UserRequestSchema,
    UserResponseSchema,
)

router = APIRouter(prefix="/api/v1")


@router.post("/users", response_model=UserResponseSchema, status_code=201)
async def create_user(
    data: UserRequestSchema, service: ServiceDep
) -> UserResponseSchema:
    user = await service.repo.add_user(data)
    return UserResponseSchema.model_validate(user, from_attributes=True)


@router.post("/users/{user_id}", response_model=bool, status_code=201)
async def send_notification(
    user_id: int, data: NotificationRequestSchema, service: ServiceDep
) -> bool:
    await service.notify(user_id, data.msg)
    return True
