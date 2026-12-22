from sqlalchemy.orm import Session
from sqlalchemy import delete, select

from ..models import Block, User, Friendship
from ..core.exceptions import UserNotFoundError, SelfBlockError, \
    NotBlockedError, AlreadyBlockedError


def block_user(db: Session, blocker_id: int, blocked_id: int) -> Block:
    if blocker_id == blocked_id:
        raise SelfBlockError(f"User '{blocker_id}' tried to self-block.")
    blocker = db.get(User, blocker_id)
    if blocker is None:
        raise UserNotFoundError(f"User '{blocker_id}' not found.")
    blocked = db.get(User, blocked_id)
    if blocked is None:
        raise UserNotFoundError(f"User '{blocked_id}' not found.")
    block = db.get(Block, (blocker_id, blocked_id))
    if block is not None:
        raise AlreadyBlockedError(f"User '{blocker_id}' already blocked "
                                  f"user '{blocked_id}'.")

    # At this point the block is acceptable
    block = Block(blocker_id=blocker_id, blocked_id=blocked_id)
    # Friendships and pending requests between both users disappear.
    db.execute(delete(Friendship).where(
        ((Friendship.requester_id == blocker_id) &
         (Friendship.addressee_id == blocked_id)) |
        ((Friendship.requester_id == blocked_id) &
         (Friendship.addressee_id == blocker_id))
    ))
    db.add(block)
    db.commit()
    db.refresh(block)
    return block


def unblock_user(db: Session, blocker_id: int, blocked_id: int) -> None:
    block = db.get(Block, (blocker_id, blocked_id))
    if block is None:
        raise NotBlockedError(f"User '{blocker_id}' did not block "
                              f"user '{blocked_id}'.")

    db.delete(block)
    db.commit()


def get_blocked_users(db: Session, user_id: int) -> list[User]:
    if db.get(User, user_id) is None:
        raise UserNotFoundError(f"User '{user_id}' not found.")

    stmt = select(User).join(Block, Block.blocked_id == User.id).where(
        Block.blocker_id == user_id
    )
    blocked_users = db.execute(stmt).scalars().all()
    return list(blocked_users)
