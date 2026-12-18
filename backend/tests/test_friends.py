import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.services.friends import send_friend_request, accept_friend_request, \
    reject_friend_request, cancel_friend_request, remove_friend, \
    get_friends, get_incoming_requests, get_outgoing_requests
from app.core.exceptions import UserNotFoundError, BlockedError, \
    SelfFriendRequestError, FriendRequestAlreadySentError, \
    FriendRequestNotFoundError, AlreadyFriendsError, NotFriendsError
from app.models import Friendship
from app.core.constants import FRIENDSHIP_ACCEPTED_TXT, FRIENDSHIP_PENDING_TXT
from tests.helpers import create_user, create_block, create_friendship

UNKNOWN_USER_ID = -1000


# SEND

def test_send_friend_request(db: Session) -> None:
    user_1 = create_user(db, "user_1")
    user_2 = create_user(db, "user_2")
    friendship = send_friend_request(db, user_1.id, user_2.id)
    assert friendship.status == FRIENDSHIP_PENDING_TXT, \
        "A new friend request should be pending."
    assert db.get(Friendship, (user_1.id, user_2.id)) is not None, \
        "The request was not added to the database."


def test_self_friend_request_error(db: Session) -> None:
    user = create_user(db, "user")
    with pytest.raises(SelfFriendRequestError):
        send_friend_request(db, user.id, user.id)


def test_send_request_user_not_found_error(db: Session) -> None:
    user = create_user(db, "user")
    with pytest.raises(UserNotFoundError):
        send_friend_request(db, UNKNOWN_USER_ID, user.id)
    with pytest.raises(UserNotFoundError):
        send_friend_request(db, user.id, UNKNOWN_USER_ID)


def test_send_request_to_blocked_user_error(db: Session) -> None:
    blocker = create_user(db, "blocker")
    blocked = create_user(db, "blocked")
    create_block(db, blocker, blocked)
    with pytest.raises(BlockedError):
        send_friend_request(db, blocker.id, blocked.id)
    with pytest.raises(BlockedError):
        send_friend_request(db, blocked.id, blocker.id)


def test_send_request_twice_error(db: Session) -> None:
    user_1 = create_user(db, "user_1")
    user_2 = create_user(db, "user_2")
    send_friend_request(db, user_1.id, user_2.id)
    with pytest.raises(FriendRequestAlreadySentError):
        send_friend_request(db, user_1.id, user_2.id)


def test_send_request_already_friends_error(db: Session) -> None:
    user_1 = create_user(db, "user_1")
    user_2 = create_user(db, "user_2")
    create_friendship(db, user_1, user_2)
    with pytest.raises(AlreadyFriendsError):
        send_friend_request(db, user_1.id, user_2.id)
    with pytest.raises(AlreadyFriendsError):
        send_friend_request(db, user_2.id, user_1.id)


def test_crossed_requests_become_friendship(db: Session) -> None:
    user_1 = create_user(db, "user_1")
    user_2 = create_user(db, "user_2")
    send_friend_request(db, user_1.id, user_2.id)
    friendship = send_friend_request(db, user_2.id, user_1.id)
    assert friendship.status == FRIENDSHIP_ACCEPTED_TXT, \
        "A request answered with another request should be accepted."
    assert db.get(Friendship, (user_2.id, user_1.id)) is None, \
        "A second row for the same pair should not be created."


def test_database_rejects_second_row_for_same_pair(db: Session) -> None:
    user_1 = create_user(db, "user_1")
    user_2 = create_user(db, "user_2")
    create_friendship(db, user_1, user_2, FRIENDSHIP_PENDING_TXT)
    with pytest.raises(IntegrityError):
        create_friendship(db, user_2, user_1, FRIENDSHIP_PENDING_TXT)
    db.rollback()


# ANSWER

def test_accept_friend_request(db: Session) -> None:
    requester = create_user(db, "requester")
    addressee = create_user(db, "addressee")
    send_friend_request(db, requester.id, addressee.id)
    friendship = accept_friend_request(db, addressee.id, requester.id)
    assert friendship.status == FRIENDSHIP_ACCEPTED_TXT, \
        "The friend request was not accepted."


def test_accept_request_not_found_error(db: Session) -> None:
    user_1 = create_user(db, "user_1")
    user_2 = create_user(db, "user_2")
    with pytest.raises(FriendRequestNotFoundError):
        accept_friend_request(db, user_1.id, user_2.id)


def test_requester_cannot_accept_own_request(db: Session) -> None:
    requester = create_user(db, "requester")
    addressee = create_user(db, "addressee")
    send_friend_request(db, requester.id, addressee.id)
    with pytest.raises(FriendRequestNotFoundError):
        accept_friend_request(db, requester.id, addressee.id)


def test_accept_already_accepted_error(db: Session) -> None:
    requester = create_user(db, "requester")
    addressee = create_user(db, "addressee")
    create_friendship(db, requester, addressee)
    with pytest.raises(AlreadyFriendsError):
        accept_friend_request(db, addressee.id, requester.id)


def test_reject_friend_request(db: Session) -> None:
    requester = create_user(db, "requester")
    addressee = create_user(db, "addressee")
    send_friend_request(db, requester.id, addressee.id)
    reject_friend_request(db, addressee.id, requester.id)
    assert db.get(Friendship, (requester.id, addressee.id)) is None, \
        "The rejected request still exists."


def test_reject_accepted_friendship_error(db: Session) -> None:
    requester = create_user(db, "requester")
    addressee = create_user(db, "addressee")
    create_friendship(db, requester, addressee)
    with pytest.raises(AlreadyFriendsError):
        reject_friend_request(db, addressee.id, requester.id)
    assert db.get(Friendship, (requester.id, addressee.id)) is not None, \
        "An accepted friendship should not be removed by a rejection."


def test_cancel_friend_request(db: Session) -> None:
    requester = create_user(db, "requester")
    addressee = create_user(db, "addressee")
    send_friend_request(db, requester.id, addressee.id)
    cancel_friend_request(db, requester.id, addressee.id)
    assert db.get(Friendship, (requester.id, addressee.id)) is None, \
        "The cancelled request still exists."


def test_cancel_request_not_found_error(db: Session) -> None:
    requester = create_user(db, "requester")
    addressee = create_user(db, "addressee")
    send_friend_request(db, requester.id, addressee.id)
    # Only the one who sent it can cancel it.
    with pytest.raises(FriendRequestNotFoundError):
        cancel_friend_request(db, addressee.id, requester.id)


# REMOVE

def test_remove_friend_from_both_sides(db: Session) -> None:
    user_1 = create_user(db, "user_1")
    user_2 = create_user(db, "user_2")
    create_friendship(db, user_1, user_2)
    remove_friend(db, user_2.id, user_1.id)
    assert db.get(Friendship, (user_1.id, user_2.id)) is None, \
        "The friendship still exists after removing it."


def test_remove_not_friend_error(db: Session) -> None:
    user_1 = create_user(db, "user_1")
    user_2 = create_user(db, "user_2")
    with pytest.raises(NotFriendsError):
        remove_friend(db, user_1.id, user_2.id)


def test_remove_pending_request_is_not_friend_error(db: Session) -> None:
    user_1 = create_user(db, "user_1")
    user_2 = create_user(db, "user_2")
    send_friend_request(db, user_1.id, user_2.id)
    with pytest.raises(NotFriendsError):
        remove_friend(db, user_1.id, user_2.id)


# LISTS

def test_get_friends(db: Session) -> None:
    user_1 = create_user(db, "user_1")
    user_2 = create_user(db, "user_2")
    user_3 = create_user(db, "user_3")
    user_4 = create_user(db, "user_4")
    create_friendship(db, user_1, user_2)
    create_friendship(db, user_3, user_1)
    create_friendship(db, user_1, user_4, FRIENDSHIP_PENDING_TXT)
    friend_ids = {friend.id for friend in get_friends(db, user_1.id)}
    assert friend_ids == {user_2.id, user_3.id}, \
        f"User '{user_1.id}' friends should be '{user_2.id}' and " \
        f"'{user_3.id}', in both directions and without pending requests."
    assert [f.id for f in get_friends(db, user_2.id)] == [user_1.id], \
        f"User '{user_2.id}' should only be friend of '{user_1.id}'."


def test_get_friends_empty(db: Session) -> None:
    user = create_user(db, "user")
    assert get_friends(db, user.id) == [], \
        f"User '{user.id}' friend list should be empty."


def test_get_requests(db: Session) -> None:
    requester = create_user(db, "requester")
    addressee = create_user(db, "addressee")
    send_friend_request(db, requester.id, addressee.id)
    incoming = get_incoming_requests(db, addressee.id)
    outgoing = get_outgoing_requests(db, requester.id)
    assert [u.id for u in incoming] == [requester.id], \
        f"User '{addressee.id}' should have one incoming request."
    assert [u.id for u in outgoing] == [addressee.id], \
        f"User '{requester.id}' should have one outgoing request."
    assert get_incoming_requests(db, requester.id) == [], \
        f"User '{requester.id}' should not have incoming requests."
    assert get_outgoing_requests(db, addressee.id) == [], \
        f"User '{addressee.id}' should not have outgoing requests."


def test_accepted_friendship_is_not_request(db: Session) -> None:
    user_1 = create_user(db, "user_1")
    user_2 = create_user(db, "user_2")
    create_friendship(db, user_1, user_2)
    assert get_incoming_requests(db, user_2.id) == []
    assert get_outgoing_requests(db, user_1.id) == []


def test_lists_user_not_found_error(db: Session) -> None:
    for list_function in (get_friends, get_incoming_requests,
                          get_outgoing_requests):
        with pytest.raises(UserNotFoundError):
            list_function(db, UNKNOWN_USER_ID)
