import pytest
from sqlalchemy.orm import Session

from app.services.users import register_user
from app.core.security import verify_password
from app.models import User
from app.core.exceptions import EmailAlreadyUsedError, \
    UsernameAlreadyUsedError


def test_correct_registration(db: Session) -> None:
    username = "user"
    email = "email@email.com"
    pwd = "easy"
    user = register_user(db, username, email, pwd)
    assert user.username == username and user.email == email, \
        "User data registration is not correct."
    assert verify_password(pwd, user.hashed_password), \
        "User password was not hashed correctly."


def test_hashed_pwd(db: Session) -> None:
    username = "user"
    email = "email@email.com"
    pwd = "easy"
    user = register_user(db, username, email, pwd)
    assert pwd != user.hashed_password, \
        "The hashed password must be different from the original password."


def test_mail_already_used(db: Session) -> None:
    username_1 = "user_1"
    email_1 = "email@email.com"
    pwd_1 = "easy"
    register_user(db, username_1, email_1, pwd_1)
    username_2 = "user_2"
    email_2 = "email@email.com"
    pwd_2 = "easy"
    with pytest.raises(EmailAlreadyUsedError):
        register_user(db, username_2, email_2, pwd_2)


def test_username_already_used(db: Session) -> None:
    username_1 = "user"
    email_1 = "email1@email.com"
    pwd_1 = "easy"
    register_user(db, username_1, email_1, pwd_1)
    username_2 = "user"
    email_2 = "email2@email.com"
    pwd_2 = "easy"
    with pytest.raises(UsernameAlreadyUsedError):
        register_user(db, username_2, email_2, pwd_2)


def test_registration_was_done(db: Session) -> None:
    username = "user"
    email = "email@email.com"
    pwd = "easy"
    user = register_user(db, username, email, pwd)
    assert db.get(User, user.id) is not None, \
        "User registration was not done correctly."
