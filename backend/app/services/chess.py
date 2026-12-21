from sqlalchemy.orm import Session

from ..models import Match, MatchPlayer, User
from ..core.constants import GAME_CHESS
from ..core.exceptions import UserNotFoundError

WHITE_SEAT = 0
BLACK_SEAT = 1


def create_chess_match(db: Session, user_id: int) -> Match:
    if db.get(User, user_id) is None:
        raise UserNotFoundError(f"User '{user_id}' not found.")

    match = Match(game=GAME_CHESS)
    db.add(match)
    # Sends the INSERT without committing, so the match gets its id.
    db.flush()
    db.add(MatchPlayer(match_id=match.id, seat=WHITE_SEAT, user_id=user_id))
    db.commit()
    db.refresh(match)
    return match
