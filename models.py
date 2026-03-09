from pydantic import BaseModel
from typing import Optional


class api_response(BaseModel):
    success: bool
    message: str


class User(BaseModel):
    email: Optional[str] = None
    phoneNumber: Optional[str] = None


class UserResponse(BaseModel):
    primaryContactId: int
    emails: list[str]
    phoneNumbers: list[str]
    secondaryContactIds: list[int]
