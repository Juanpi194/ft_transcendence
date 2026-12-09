import pytest
from sqlalchemy.orm import Session

from app.services.follows import follow_user, get_followers, \
    get_pending_requests, get_followed_users
from app.core.exceptions import UserNotFoundError
from tests.helpers import create_user


def test_list_followers(db: Session) -> None:
    follower = create_user(db, "follower")
    followed = create_user(db, "followed")
    follow_user(db, follower.id, followed.id)
    followers = get_followers(db, followed.id)
    assert (len(followers) == 1 and followers[0].id == follower.id), \
        f"Followers list should only contain user '{follower.id}'."
    assert len(get_followers(db, follower.id)) == 0, \
        f"User '{follower.id}' should not have any follower."


def test_list_pending_requests(db: Session) -> None:
    follower = create_user(db, "follower")
    followed = create_user(db, "followed", is_private=True)
    follow_user(db, follower.id, followed.id)
    followers = get_followers(db, followed.id)
    pending_requests = get_pending_requests(db, followed.id)
    assert len(followers) == 0, \
        f"User '{followed.id}' should not have any follower yet."
    assert (len(pending_requests) == 1 and
            pending_requests[0].id == follower.id), \
        f"User '{followed.id}' pending requests should only have user " \
        f"'{follower.id}'."


def test_list_followed_users(db: Session) -> None:
    follower = create_user(db, "follower")
    followed = create_user(db, "followed")
    follow_user(db, follower.id, followed.id)
    followed_users = get_followed_users(db, follower.id)
    assert (len(followed_users) == 1 and
            followed_users[0].id == followed.id), \
        f"User '{follower.id}' followed list should have user " \
        f"'{followed.id}' and only that one."
    assert len(get_followed_users(db, followed.id)) == 0, \
        f"User '{followed.id}' followed list should be empty."


def test_user_not_found_in_list_requests(db: Session) -> None:
    unknown_user_id = -1000
    with pytest.raises(UserNotFoundError):
        get_followers(db, unknown_user_id)
    with pytest.raises(UserNotFoundError):
        get_pending_requests(db, unknown_user_id)
    with pytest.raises(UserNotFoundError):
        get_followed_users(db, unknown_user_id)
