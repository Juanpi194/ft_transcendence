from dataclasses import dataclass

from sqlalchemy import select, func
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from ..models import User, Block, Follow
from ..core.exceptions import EmailAlreadyUsedError, UsernameAlreadyUsedError, \
    InvalidCredentialsError, UserNotFoundError
from ..core.security import hash_password, verify_password
from ..core.constants import SEARCH_RESULTS_LIMIT, FOLLOW_PENDING_TXT, \
    FOLLOW_ACCEPTED_TXT
from ..core.enums import Relationship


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

# User profile ---

@dataclass
class UserProfileData:
    user: User
    relationship: Relationship
    followers_count: int | None = None
    following_count: int | None = None


def _get_relationship(db: Session,
                      viewer_id: int,
                      target_id: int) -> Relationship:
    if viewer_id == target_id:
        return Relationship.SELF
    follow = db.get(Follow, (viewer_id, target_id))
    if follow is not None:
        if follow.status == FOLLOW_PENDING_TXT:
            return Relationship.PENDING
        return Relationship.FOLLOWING
    if db.get(Block, (viewer_id, target_id)) is not None:
        return Relationship.BLOCKED
    return Relationship.NONE


def _count_followers(db: Session, user_id: int) -> int:
    stmt = select(func.count()).select_from(Follow).where(
        (Follow.followed_id == user_id) &
        (Follow.status == FOLLOW_ACCEPTED_TXT))
    return db.execute(stmt).scalar_one()


def _count_following(db: Session, user_id: int) -> int:
    stmt = select(func.count()).select_from(Follow).where(
        (Follow.follower_id == user_id) &
        (Follow.status == FOLLOW_ACCEPTED_TXT)
    )
    return db.execute(stmt).scalar_one()


def get_user_profile(db: Session,
                     viewer_id: int,
                     target_id: int) -> UserProfileData:
    
    target = db.get(User, target_id)
    if target is None or not target.is_active:
        raise UserNotFoundError(f"Target user '{target_id}' "
                                "could not be found.")
    if db.get(Block, (target_id, viewer_id)) is not None:
        raise UserNotFoundError(f"Target user '{target_id}' "
                                "could not be found.")
    relationship = _get_relationship(db, viewer_id, target_id)
    if relationship is Relationship.BLOCKED:
        return UserProfileData(target, relationship)
    if (relationship is Relationship.SELF or
        relationship is Relationship.FOLLOWING or
        not target.is_private):
        return UserProfileData(target, relationship,
                               _count_followers(db, target.id),
                               _count_following(db, target.id))
    return UserProfileData(target, relationship)


def update_profile(db: Session, user_id: int,
                   username: str | None,
                   avatar_url: str | None,
                   ) -> User:
    user = db.get(User, user_id)
    if user is None:
        raise UserNotFoundError("User not found.")
    if username is not None and username != user.username:
        if _is_username_used(db, username):
            raise UsernameAlreadyUsedError(f"Name '{username}' "
                                           "is already used.")
        user.username = username
    if avatar_url is not None:
        user.avatar_url = avatar_url
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise UsernameAlreadyUsedError(f"New name "
                                       "is already used.")
    db.refresh(user)
    return user
