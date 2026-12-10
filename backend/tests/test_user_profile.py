import pytest
from sqlalchemy.orm import Session

from app.services.users import get_user_profile
from app.core.enums import Relationship
from app.services.blocks import block_user
from app.services.follows import follow_user
from app.core.exceptions import UserNotFoundError
from tests.helpers import create_user


def test_public_profile(db: Session) -> None:
    user_1 = create_user(db, "user_1")
    user_2 = create_user(db, "user_2")
    user_2_profile = get_user_profile(db, user_1.id, user_2.id)
    assert user_2_profile.relationship is Relationship.NONE, \
        f"Relationship between user '{user_1.id}' and '{user_2.id}' " \
        "should not exist."
    assert (user_2_profile.followers_count is not None and
            user_2_profile.following_count is not None), \
        f"User '{user_2.id}'s profile should be visible."


def test_self_profile(db: Session) -> None:
    user = create_user(db, "user")
    user_self_profile = get_user_profile(db, user.id, user.id)
    assert user_self_profile.relationship is Relationship.SELF, \
        "Relationship should be SELF."


def test_user_not_found_because_of_block(db: Session) -> None:
    blocker = create_user(db, "blocker")
    blocked = create_user(db, "blocked")
    block_user(db, blocker.id, blocked.id)
    with pytest.raises(UserNotFoundError):
        get_user_profile(db, blocked.id, blocker.id)


def test_blocked_user_profile(db: Session) -> None:
    blocker = create_user(db, "blocker")
    blocked = create_user(db, "blocked")
    block_user(db, blocker.id, blocked.id)
    blocked_profile = get_user_profile(db, blocker.id, blocked.id)
    assert blocked_profile.relationship is Relationship.BLOCKED, \
        "Relationship should be BLOCKED."
    assert (blocked_profile.followers_count is None and
            blocked_profile.following_count is None), \
        "Following and followers counters should not be visible."


def test_not_followed_private_account(db: Session) -> None:
    user = create_user(db, "user")
    private_user = create_user(db, "private_user", is_private=True)
    private_user_profile = get_user_profile(db, user.id, private_user.id)
    assert (private_user_profile.following_count is None and
            private_user_profile.followers_count is None), \
        "Following and followers counter of a private " \
        "account should not be visible."


def test_follow_counter_works(db: Session) -> None:
    user_1 = create_user(db, "user_1")
    user_2 = create_user(db, "user_2")
    user_2_profile = get_user_profile(db, user_1.id, user_2.id)
    assert user_2_profile.followers_count == 0, \
        f"User '{user_2.id}' should not have any follower yet."
    follow_user(db, user_1.id, user_2.id)
    user_2_profile = get_user_profile(db, user_1.id, user_2.id)
    assert user_2_profile.followers_count == 1, \
        f"User '{user_2.id}' should have 1 follower."
