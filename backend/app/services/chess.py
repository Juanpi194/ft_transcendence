from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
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
        


def load_chess_game(db: Session, match_id: int) -> Game:
    rows = db.query(MatchMove).filter_by(match_id=match_id) \
        .order_by(MatchMove.ply).all()
    return Game.from_moves([row.move for row in rows])


def _get_match_in_progress(db: Session, match_id: int,
                           user_id: int) -> tuple[Match, MatchPlayer]:
    match = db.get(Match, match_id)
    if match is None or match.game != GAME_CHESS:
        raise MatchNotFoundError(f"Chess match {match_id} not found.")
    if match.status != MATCH_IN_PROGRESS_TXT:
        raise MatchNotInProgressError(f"Match {match_id} is not in progress.")
    player = db.query(MatchPlayer) \
        .filter_by(match_id=match_id, user_id=user_id).first()
    if player is None:
        raise NotInMatchError(f"User '{user_id}' does not play in match "
                              f"{match_id}.")
    return match, player


def _finish_match(db: Session, match: Match, winner_seat: int | None) -> None:
    """winner_seat is None for a draw: both players get placement 1."""
    match.status = MATCH_FINISHED_TXT
    match.finished_at = func.now()
    for player in db.query(MatchPlayer).filter_by(match_id=match.id):
        won = winner_seat is None or player.seat == winner_seat
        player.placement = 1 if won else 2


def play_chess_move(db: Session, match_id: int, user_id: int,
                    move: str) -> Game:
    match, player = _get_match_in_progress(db, match_id, user_id)
    game = load_chess_game(db, match_id)
    turn_seat = WHITE_SEAT if game.white_to_move else BLACK_SEAT
    if player.seat != turn_seat:
        raise NotYourTurnError(f"It is not the turn of user '{user_id}'.")

    # Raises IllegalMoveError before anything is written.
    game.play(move)
    db.add(MatchMove(match_id=match_id, ply=len(game.moves), move=move))
    result = game.result()
    if result is not None:
        winner_seats = {"white": WHITE_SEAT, "black": BLACK_SEAT, "draw": None}
        _finish_match(db, match, winner_seats[result])
    try:
        db.commit()
    except IntegrityError:
        # Another move for this ply was saved first (double click, two tabs).
        db.rollback()
        raise NotYourTurnError(f"Match {match_id} changed, reload it.")
    return game


def resign_chess_match(db: Session, match_id: int, user_id: int) -> Match:
    match, player = _get_match_in_progress(db, match_id, user_id)
    winner_seat = BLACK_SEAT if player.seat == WHITE_SEAT else WHITE_SEAT
    _finish_match(db, match, winner_seat)
    db.commit()
    db.refresh(match)
    return match
