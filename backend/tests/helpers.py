from sqlalchemy.orm import Session

from app.models import User, Block, Friendship, Match
from app.core.constants import FRIENDSHIP_ACCEPTED_TXT


def create_user(db: Session, username: str) -> User:
    """
    Creates a user for the database. It does add it and commit it.
    """
    user = User(username=username,
                email=f"{username}@test.com",
                hashed_password="default_password")
    db.add(user)
    db.commit()
    return user


def create_block(db: Session, blocker: User, blocked: User) -> Block:
    """
    Creates a block for the database. It does add it and commit it.
    """
    block = Block(blocker_id=blocker.id,
                  blocked_id=blocked.id)
    db.add(block)
    db.commit()
    return block


def create_friendship(db: Session, requester: User, addressee: User,
                      status: str = FRIENDSHIP_ACCEPTED_TXT) -> Friendship:
    """
    Creates a friendship row for the database. It does add it and commit it.
    """
    friendship = Friendship(requester_id=requester.id,
                            addressee_id=addressee.id,
                            status=status)
    db.add(friendship)
    db.commit()
    return friendship


def create_match(db: Session, game: str) -> Match:
    """
    Creates a match for the database. It does add it and commit it.
    """
    match = Match(game=game)
    db.add(match)
    db.commit()
    return match
