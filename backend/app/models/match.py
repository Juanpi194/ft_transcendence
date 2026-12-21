"""
Each class represents a SQL table
"""

from sqlalchemy import Column, Integer, String, Boolean, DateTime, \
    ForeignKey, CheckConstraint, UniqueConstraint, text, func

from ..database import Base
from ..core.constants import GAMES, GAME_MAX_LEN, MATCH_STATUSES, \
    MATCH_STATUS_MAX_LEN, MATCH_WAITING_TXT, MAX_SEATS, CHESS_MOVE_MAX_LEN


def _sql_values(values: tuple[str, ...]) -> str:
    return ", ".join(f"'{value}'" for value in values)


class Match(Base):
    """
    One game of chess or parchís: what game it is, its state and when it
    started and ended. Its moves are in match_moves.
    """
    __tablename__ = "matches"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    game = Column(String(GAME_MAX_LEN), nullable=False, index=True)
    status = Column(String(MATCH_STATUS_MAX_LEN), nullable=False,
                    server_default=MATCH_WAITING_TXT)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    started_at = Column(DateTime, nullable=True)
    finished_at = Column(DateTime, nullable=True)

    __table_args__ = (
        CheckConstraint(f"game IN ({_sql_values(GAMES)})",
                        name="match_game_values"),
        CheckConstraint(f"status IN ({_sql_values(MATCH_STATUSES)})",
                        name="match_status_values"),
    )


class MatchPlayer(Base):
    """
    One seat of a match. In chess seat 0 is white and seat 1 is black;
    in parchís each seat is a colour.
    """
    __tablename__ = "match_players"

    match_id = Column(Integer, ForeignKey("matches.id", ondelete="CASCADE"),
                      primary_key=True)
    seat = Column(Integer, primary_key=True)
    # NULL when the seat is the AI, or when the account was deleted
    # (the match stays in the other players' history).
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"),
                     nullable=True, index=True)
    is_ai = Column(Boolean, server_default=text("false"), nullable=False)
    # 1 = winner. Ties share a placement. NULL while the match is going on.
    placement = Column(Integer, nullable=True)

    __table_args__ = (
        CheckConstraint(f"seat >= 0 AND seat < {MAX_SEATS}",
                        name="match_player_seat_range"),
        CheckConstraint("placement IS NULL OR placement >= 1",
                        name="match_player_placement_positive"),
        CheckConstraint("NOT (is_ai AND user_id IS NOT NULL)",
                        name="match_player_ai_has_no_user"),
        UniqueConstraint("match_id", "user_id",
                         name="uq_match_players_user"),
    )


class MatchMove(Base):
    """
    One move of a match, saved as soon as it is played. The list of moves
    of a match, ordered by ply, is enough to rebuild the board.
    """
    __tablename__ = "match_moves"

    match_id = Column(Integer, ForeignKey("matches.id", ondelete="CASCADE"),
                      primary_key=True)
    # 1 for the first move of the match, 2 for the second...
    ply = Column(Integer, primary_key=True)
    # UCI notation: "e2e4", or "e7e8q" for a promotion.
    move = Column(String(CHESS_MOVE_MAX_LEN), nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    __table_args__ = (
        CheckConstraint("ply >= 1", name="match_move_ply_positive"),
    )
