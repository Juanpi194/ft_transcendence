import pytest
from sqlalchemy.orm import Session

from app.services.blocks import block_user
from app.core.exceptions import SelfBlockError, UserNotFoundError, \
    AlreadyBlockedError
from app.models import Friendship
from app.core.constants import FRIENDSHIP_PENDING_TXT
from tests.helpers import create_user, create_friendship


def test_block_user(db: Session) -> None:
    user_1 = create_user(db, "user_1")
    user_2 = create_user(db, "user_2")
    block = block_user(db, user_1.id, user_2.id)
    assert block is not None, \
        "The block was not created."
    assert block.blocker_id == user_1.id, \
        "The block does not have the right blocker id."
    assert block.blocked_id == user_2.id, \
        "The block does not have the right blocked id."


def test_autoblock_error(db: Session) -> None:
    user = create_user(db, "user")
    with pytest.raises(SelfBlockError):
        block_user(db, user.id, user.id)


def test_user_that_blocks_not_found(db: Session) -> None:
    unknown_user_id = -1000
    user = create_user(db, "user")
    with pytest.raises(UserNotFoundError):
        block_user(db, unknown_user_id, user.id)


def test_block_user_not_found_error(db: Session) -> None:
    user = create_user(db, "user")
    unknown_user_id = -1000
    with pytest.raises(UserNotFoundError):
        block_user(db, user.id, unknown_user_id)


def test_block_removes_friendship(db: Session) -> None:
    user_1 = create_user(db, "user_1")
    user_2 = create_user(db, "user_2")
    create_friendship(db, user_2, user_1)
    block_user(db, user_1.id, user_2.id)
    assert db.get(Friendship, (user_2.id, user_1.id)) is None, \
        "The friendship was not removed."


def test_block_removes_pending_request(db: Session) -> None:
    user_1 = create_user(db, "user_1")
    user_2 = create_user(db, "user_2")
    create_friendship(db, user_1, user_2, FRIENDSHIP_PENDING_TXT)
    block_user(db, user_1.id, user_2.id)
    assert db.get(Friendship, (user_1.id, user_2.id)) is None, \
        "The pending request was not removed."


def test_block_only_removes_friendship_between_both_users(
        db: Session) -> None:
    user_1 = create_user(db, "user1")
    user_2 = create_user(db, "user2")
    user_3 = create_user(db, "user3")
    create_friendship(db, user_1, user_2)
    create_friendship(db, user_1, user_3)
    create_friendship(db, user_3, user_2)
    block_user(db, user_1.id, user_2.id)
    assert db.get(Friendship, (user_1.id, user_2.id)) is None, \
        "The friendship between the blocked users should not exist."
    for pair in [(user_1.id, user_3.id), (user_3.id, user_2.id)]:
        assert db.get(Friendship, pair) is not None, \
            f"The friendship between '{pair[0]}' and '{pair[1]}' " \
            "should exist."


def test_already_blocked_error(db: Session) -> None:
    user_1 = create_user(db, "user_1")
    user_2 = create_user(db, "user_2")
    block_user(db, user_1.id, user_2.id)
    with pytest.raises(AlreadyBlockedError):
        block_user(db, user_1.id, user_2.id)
