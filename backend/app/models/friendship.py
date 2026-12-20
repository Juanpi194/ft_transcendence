"""
Each class represents a SQL table
"""

from sqlalchemy import Column, Integer, String, DateTime, Index, \
    ForeignKey, CheckConstraint, func

from ..database import Base
from ..core.constants import FRIENDSHIP_STATUS_MAX_LEN, \
    FRIENDSHIP_ACCEPTED_TXT, FRIENDSHIP_PENDING_TXT


class Friendship(Base):
    """
    One row per pair of users: either a pending request
    (requester -> addressee) or an accepted friendship.
    """
    __tablename__ = "friendships"

    requester_id = Column(Integer,
                          ForeignKey("users.id", ondelete="CASCADE"),
                          primary_key=True)
    addressee_id = Column(Integer,
                          ForeignKey("users.id", ondelete="CASCADE"),
                          primary_key=True,
                          index=True)
    status = Column(String(FRIENDSHIP_STATUS_MAX_LEN), nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    __table_args__ = (
        CheckConstraint("requester_id <> addressee_id",
                        name="disallow_self_friendship"),
        CheckConstraint(
            f"status IN ('{FRIENDSHIP_ACCEPTED_TXT}', "
            f"'{FRIENDSHIP_PENDING_TXT}')",
            name="friendship_status_values"),
        # A pair of users can only have one row, whatever the direction.
        Index("uq_friendships_pair",
              func.least(requester_id, addressee_id),
              func.greatest(requester_id, addressee_id),
              unique=True),
    )
