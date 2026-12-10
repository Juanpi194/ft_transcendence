import string

from pydantic import BaseModel, EmailStr, Field, field_validator, \
    ConfigDict

from .core.constants import USERNAME_MIN_LEN, USERNAME_MAX_LEN, \
    PASSWORD_MIN_LEN, PASSWORD_MAX_LEN, \
    PASSWORD_REQUIRES_NUMBER, PASSWORD_REQUIRES_SYMBOL, \
    URL_MAX_LEN
from .core.enums import Relationship


def _str_has_number(s: str) -> bool:
    for c in s:
        if c.isdigit():
            return True
    return False


def _str_has_symbol(s: str) -> bool:
    for c in s:
        if c in string.punctuation:
            return True
    return False


class UserCreate(BaseModel):
    username: str = Field(..., min_length=USERNAME_MIN_LEN,
                          max_length=USERNAME_MAX_LEN)
    email: EmailStr
    password: str = Field(..., min_length=PASSWORD_MIN_LEN,
                          max_length=PASSWORD_MAX_LEN)

    @field_validator("password", mode="after")
    @classmethod
    def validate_password(cls, pwd: str) -> str:
        if PASSWORD_REQUIRES_NUMBER and not _str_has_number(pwd):
            raise ValueError("Password requires at least one digit.")
        if PASSWORD_REQUIRES_SYMBOL and not _str_has_symbol(pwd):
            raise ValueError("Password requires at least one symbol.")
        return pwd

    # TODO: Name validation (Spaces checks for example)


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    is_active: bool
    model_config = ConfigDict(from_attributes=True)


class UserUpdate(BaseModel):
    username: str | None = Field(
        None,
        min_length=USERNAME_MIN_LEN,
        max_length=USERNAME_MAX_LEN
        )
    avatar_url: str | None = Field(
        None, max_length=URL_MAX_LEN
        )

    # TODO: Name validation (Spaces checks for example)


class UserSummary(BaseModel):
    id: int
    username: str
    avatar_url: str | None
    model_config = ConfigDict(from_attributes=True)


class UserProfile(BaseModel):
    id: int
    username: str
    avatar_url: str | None
    is_private: bool
    relationship: Relationship
    followers_count: int | None = None
    following_count: int | None = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str
