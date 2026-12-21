from sqlalchemy import func
from sqlalchemy.orm import Session

from ..models import Match, MatchPlayer, MatchMove, User
from ..games.chess.game import Game
from ..core.constants import GAME_CHESS, MATCH_WAITING_TXT, \
    MATCH_IN_PROGRESS_TXT, MATCH_FINISHED_TXT
from ..core.exceptions import UserNotFoundError, MatchNotFoundError, \
    MatchNotJoinableError, AlreadyInMatchError, NotInMatchError, \
    MatchNotInProgressError, NotYourTurnError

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

def join_chess_match(db: Session, match_id: int, user_id: int) -> Match:
    match = db.get(Match, match_id)
    if match is None:
        raise MatchNotFoundError(f"Match {match_id} not found.")
    if match.game != GAME_CHESS or match.status != MATCH_WAITING_TXT:
        raise MatchNotJoinableError(f"Match {match_id} is not a chess match "
                                    f"waiting for players.")
    if db.get(User, user_id) is None:
        raise UserNotFoundError(f"User '{user_id}' not found.")
    white = db.get(MatchPlayer, (match_id, WHITE_SEAT))
    if white is not None and white.user_id == user_id:
        raise AlreadyInMatchError(f"User '{user_id}' is already in match "
                                  f"{match_id}.")

    db.add(MatchPlayer(match_id=match_id, seat=BLACK_SEAT, user_id=user_id))
    match.status = MATCH_IN_PROGRESS_TXT
    match.started_at = func.now()
    db.commit()
    db.refresh(match)
    return match
        
