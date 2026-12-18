from sqlalchemy.orm import Session
from sqlalchemy import select, or_, and_

from ..models import User, Block, Friendship
from ..core.constants import FRIENDSHIP_ACCEPTED_TXT, FRIENDSHIP_PENDING_TXT
from ..core.exceptions import UserNotFoundError, BlockedError, \
    SelfFriendRequestError, FriendRequestAlreadySentError, \
    FriendRequestNotFoundError, AlreadyFriendsError, NotFriendsError


def _ensure_user_exists(db: Session, user_id: int) -> None:
    if db.get(User, user_id) is None:
        raise UserNotFoundError(f"User '{user_id}' does not exist.")


def _get_pair(db: Session, user_a_id: int,
              user_b_id: int) -> Friendship | None:
    """
    Returns the row between both users, whatever its direction.
    """
    return db.get(Friendship, (user_a_id, user_b_id)) or \
        db.get(Friendship, (user_b_id, user_a_id))


def send_friend_request(db: Session, requester_id: int,
                        addressee_id: int) -> Friendship:
    """
    If the addressee had already sent a request to the requester,
    that request is accepted instead of creating a new one.
    """
    if requester_id == addressee_id:
        raise SelfFriendRequestError(f"User '{requester_id}' tried to "
                                     "befriend themselves.")
    _ensure_user_exists(db, requester_id)
    _ensure_user_exists(db, addressee_id)
    if db.get(Block, (requester_id, addressee_id)) is not None:
        raise BlockedError(f"User '{requester_id}' blocked "
                           f"'{addressee_id}'.")
    if db.get(Block, (addressee_id, requester_id)) is not None:
        raise BlockedError(f"User '{addressee_id}' blocked "
                           f"'{requester_id}'.")

    friendship = _get_pair(db, requester_id, addressee_id)
    if friendship is not None:
        if friendship.status == FRIENDSHIP_ACCEPTED_TXT:
            raise AlreadyFriendsError(f"Users '{requester_id}' and "
                                      f"'{addressee_id}' are already "
                                      "friends.")
        if friendship.requester_id == requester_id:
            raise FriendRequestAlreadySentError(
                f"User '{requester_id}' already sent a request to "
                f"'{addressee_id}'.")
        # The other user had asked first: both want it, so accept.
        friendship.status = FRIENDSHIP_ACCEPTED_TXT
        db.commit()
        return friendship

    friendship = Friendship(requester_id=requester_id,
                            addressee_id=addressee_id,
                            status=FRIENDSHIP_PENDING_TXT)
    db.add(friendship)
    db.commit()
    db.refresh(friendship)
    return friendship


def _get_pending_request(db: Session, requester_id: int,
                         addressee_id: int) -> Friendship:
    friendship = db.get(Friendship, (requester_id, addressee_id))
    if friendship is None:
        raise FriendRequestNotFoundError(f"User '{requester_id}' has not "
                                         "sent a friend request to "
                                         f"'{addressee_id}'.")
    if friendship.status == FRIENDSHIP_ACCEPTED_TXT:
        raise AlreadyFriendsError(f"Users '{requester_id}' and "
                                  f"'{addressee_id}' are already friends.")
    return friendship


def accept_friend_request(db: Session, user_id: int,
                          requester_id: int) -> Friendship:
    """
    user_id is the one that received the request and accepts it.
    """
    friendship = _get_pending_request(db, requester_id, user_id)
    friendship.status = FRIENDSHIP_ACCEPTED_TXT
    db.commit()
    return friendship


def reject_friend_request(db: Session, user_id: int,
                          requester_id: int) -> None:
    """
    user_id is the one that received the request and rejects it.
    """
    friendship = _get_pending_request(db, requester_id, user_id)
    db.delete(friendship)
    db.commit()


def cancel_friend_request(db: Session, user_id: int,
                          addressee_id: int) -> None:
    """
    user_id is the one that sent the request and takes it back.
    """
    friendship = _get_pending_request(db, user_id, addressee_id)
    db.delete(friendship)
    db.commit()


def remove_friend(db: Session, user_id: int, friend_id: int) -> None:
    friendship = _get_pair(db, user_id, friend_id)
    if friendship is None or friendship.status != FRIENDSHIP_ACCEPTED_TXT:
        raise NotFriendsError(f"Users '{user_id}' and '{friend_id}' "
                              "are not friends.")
    db.delete(friendship)
    db.commit()


def get_friends(db: Session, user_id: int) -> list[User]:
    _ensure_user_exists(db, user_id)
    # The friend is whichever side of the row is not user_id.
    stmt = select(User).join(Friendship, or_(
        and_(Friendship.requester_id == user_id,
             Friendship.addressee_id == User.id),
        and_(Friendship.addressee_id == user_id,
             Friendship.requester_id == User.id),
    )).where(Friendship.status == FRIENDSHIP_ACCEPTED_TXT)
    return list(db.execute(stmt).scalars().all())


def get_incoming_requests(db: Session, user_id: int) -> list[User]:
    """
    Users that sent a friend request to user_id that is still pending.
    """
    _ensure_user_exists(db, user_id)
    stmt = select(User).join(Friendship,
                             Friendship.requester_id == User.id).where(
        (Friendship.addressee_id == user_id) &
        (Friendship.status == FRIENDSHIP_PENDING_TXT)
    )
    return list(db.execute(stmt).scalars().all())


def get_outgoing_requests(db: Session, user_id: int) -> list[User]:
    """
    Users to whom user_id sent a friend request that is still pending.
    """
    _ensure_user_exists(db, user_id)
    stmt = select(User).join(Friendship,
                             Friendship.addressee_id == User.id).where(
        (Friendship.requester_id == user_id) &
        (Friendship.status == FRIENDSHIP_PENDING_TXT)
    )
    return list(db.execute(stmt).scalars().all())
