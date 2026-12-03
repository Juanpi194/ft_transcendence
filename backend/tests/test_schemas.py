import pytest
from app.schemas import UserCreate
from pydantic import ValidationError


def test_user_create_successfull() -> None:
    username = "user"
    email = "email@email.com"
    pwd = "easy123&"
    UserCreate(username=username, email=email, 
               password=pwd)


def test_user_create_pwd_without_numbers() -> None:
    username = "user"
    email = "email@email.com"
    pwd = "easy&"
    with pytest.raises(ValueError):
        UserCreate(username=username, email=email, 
                   password=pwd)


def test_user_create_pwd_without_symbols() -> None:
    username = "user"
    email = "email@email.com"
    pwd = "easy123"
    with pytest.raises(ValueError):
        UserCreate(username=username, email=email, 
                   password=pwd)
    


def test_user_crete_short_password() -> None:
    username = "user"
    email = "email@email.com"
    pwd = "easy123"
    with pytest.raises(ValidationError):
        UserCreate(username=username, email=email, 
                   password=pwd)


def test_user_create_long_password() -> None:
    username = "user"
    email = "email@email.com"
    pwd = "easy123"
    with pytest.raises(ValidationError):
        UserCreate(username=username, email=email, 
                   password=pwd)


def test_user_create_invalid_mail() -> None:
    username = "user"
    email = "wrong_mail"
    pwd = "easy123"
    with pytest.raises(ValidationError):
        UserCreate(username=username, email=email, 
                   password=pwd)
