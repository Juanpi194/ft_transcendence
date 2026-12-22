import pytest
from sqlalchemy.orm import Session

from app.services.users import get_user_profile
from app.core.enums import Relationship
from app.core.constants import FRIENDSHIP_PENDING_TXT
from app.services.blocks import block_user
from app.core.exceptions import UserNotFoundError
from tests.helpers import create_user, create_friendship


def test_public_profile(db: Session) -> None:
    user_1 = create_user(db, "user_1")
    user_2 = create_user(db, "user_2")
    user_2_profile = get_user_profile(db, user_1.id, user_2.id)
    assert user_2_profile.relationship is Relationship.NONE, \
        f"Relationship between user '{user_1.id}' and '{user_2.id}' " \
        "should not exist."
    assert user_2_profile.friends_count is not None, \
        f"User '{user_2.id}'s profile should be visible."


def test_self_profile(db: Session) -> None:
    user = create_user(db, "user")
    user_self_profile = get_user_profile(db, user.id, user.id)
    assert user_self_profile.relationship is Relationship.SELF, \
        "Relationship should be SELF."
    assert user_self_profile.friends_count is not None, \
        "Own friends counter should be visible."


def test_user_not_found(db: Session) -> None:
    user = create_user(db, "user")
    unknown_user_id = -1000
    with pytest.raises(UserNotFoundError):
        get_user_profile(db, user.id, unknown_user_id)


def test_inactive_user_not_found(db: Session) -> None:
    user = create_user(db, "user")
    inactive = create_user(db, "inactive")
    inactive.is_active = False
    db.commit()
    with pytest.raises(UserNotFoundError):
        get_user_profile(db, user.id, inactive.id)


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
    assert blocked_profile.friends_count is None, \
        "Friends counter should not be visible."


def test_friends_profile(db: Session) -> None:
    user_1 = create_user(db, "user_1")
    user_2 = create_user(db, "user_2")
    create_friendship(db, user_1, user_2)
    profile_1 = get_user_profile(db, user_1.id, user_2.id)
    profile_2 = get_user_profile(db, user_2.id, user_1.id)
    assert profile_1.relationship is Relationship.FRIENDS, \
        "Relationship should be FRIENDS for the user that asked."
    assert profile_2.relationship is Relationship.FRIENDS, \
        "Relationship should be FRIENDS for the user that accepted."


def test_request_sent_profile(db: Session) -> None:
    user_1 = create_user(db, "user_1")
    user_2 = create_user(db, "user_2")
    create_friendship(db, user_1, user_2, FRIENDSHIP_PENDING_TXT)
    profile = get_user_profile(db, user_1.id, user_2.id)
    assert profile.relationship is Relationship.REQUEST_SENT, \
        "Relationship should be REQUEST_SENT."


def test_request_received_profile(db: Session) -> None:
    user_1 = create_user(db, "user_1")
    user_2 = create_user(db, "user_2")
    create_friendship(db, user_1, user_2, FRIENDSHIP_PENDING_TXT)
    profile = get_user_profile(db, user_2.id, user_1.id)
    assert profile.relationship is Relationship.REQUEST_RECEIVED, \
        "Relationship should be REQUEST_RECEIVED."


def test_friends_counter_works(db: Session) -> None:
    user_1 = create_user(db, "user_1")
    user_2 = create_user(db, "user_2")
    user_3 = create_user(db, "user_3")
    user_4 = create_user(db, "user_4")
    profile = get_user_profile(db, user_1.id, user_2.id)
    assert profile.friends_count == 0, \
        f"User '{user_2.id}' should not have any friend yet."
    create_friendship(db, user_1, user_2)
    create_friendship(db, user_3, user_2)
    create_friendship(db, user_4, user_2, FRIENDSHIP_PENDING_TXT)
    profile = get_user_profile(db, user_1.id, user_2.id)
    assert profile.friends_count == 2, \
        f"User '{user_2.id}' should have 2 friends, as a pending " \
        "request is not a friendship."
