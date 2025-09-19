from pydantic import BaseModel, EmailStr, Field, field_validator


class UserRequestSchema(BaseModel):
    email: EmailStr
    phone: str

    @field_validator("phone")
    def validate_password(cls, phone: str) -> None:
        if not phone.startswith("7") or len(phone) != 11:
            raise ValueError("Phone must start with 7 and have 11 digits")
        return phone


class UserResponseSchema(BaseModel):
    id: int
    email: EmailStr
    phone: str


class NotificationRequestSchema(BaseModel):
    msg: str = Field(..., max_length=32)
