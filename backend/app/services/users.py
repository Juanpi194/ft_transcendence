from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from ..models import User, Block
from ..core.exceptions import EmailAlreadyUsedError, UsernameAlreadyUsedError, \
    InvalidCredentialsError
from ..core.security import hash_password, verify_password
from ..core.constants import SEARCH_RESULTS_LIMIT


def _is_email_used(db: Session, email: str) -> bool:
    stmt_email = select(User).where(User.email == email)
    users_with_email = db.execute(stmt_email)
    return True if users_with_email.scalars().first() is not None \
        else False


def _is_username_used(db: Session, username: str) -> bool:
    stmt_username = select(User).where(User.username == username)
    users_with_username = db.execute(stmt_username)
    return True if users_with_username.scalars().first() is not None \
        else False


def _ensure_email_and_username_available(db: Session, username: str,
                                        email: str) -> None:
    """
    Raises EmailAlreadyUsedError and UsernameAlreadyUsedError.
    """
    if _is_email_used(db, email):
        raise EmailAlreadyUsedError(f"Email {email} is already used.")
    if _is_username_used(db, username):
        raise UsernameAlreadyUsedError(f"Username {username} is already used.")


def register_user(db: Session, username: str, email: str, pwd: str) -> User:
    _ensure_email_and_username_available(db, username, email)
    new_user = User(username=username, email=email,
                    hashed_password=hash_password(pwd))
    db.add(new_user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        _ensure_email_and_username_available(db, username, email)
        raise
    db.refresh(new_user)
    return new_user


def authenticate_user(db: Session, email: str, pwd: str) -> User:
    stmt = select(User).where(User.email == email)
    user_found = db.execute(stmt).scalars().first()
    if user_found is None:
        raise InvalidCredentialsError
    if not verify_password(pwd, user_found.hashed_password):
        raise InvalidCredentialsError
    if not user_found.is_active:
        raise InvalidCredentialsError
    return user_found


def search_users(db: Session, requester_id: int, txt: str) -> list[User]:
    stmt_user_ids_that_blocked_me = select(
        Block.blocker_id).where(Block.blocked_id == requester_id
        )

    # 'not_in' accepts either a list or a statement.
    stmt = select(User).where(
        (User.username.icontains(txt, autoescape=True)) &
        (User.id.not_in(stmt_user_ids_that_blocked_me)) &
        (User.is_active) &
        (User.id != requester_id)).limit(
            SEARCH_RESULTS_LIMIT).order_by(
            User.username)
    found_users = db.execute(stmt).scalars().all()
    return list(found_users)
