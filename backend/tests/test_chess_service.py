import pytest
from sqlalchemy.orm import Session

from app.models import MatchPlayer
from app.core.constants import GAME_CHESS, GAME_PARCHIS, MATCH_WAITING_TXT, \
    MATCH_IN_PROGRESS_TXT
from app.core.exceptions import UserNotFoundError, MatchNotFoundError, \
    MatchNotJoinableError, AlreadyInMatchError
from app.services.chess import create_chess_match, join_chess_match, \
    WHITE_SEAT, BLACK_SEAT
from tests.helpers import create_user, create_match


def test_create_match_seats_creator_as_white(db: Session) -> None:
    user = create_user(db, "alice")
    match = create_chess_match(db, user.id)
    assert match.game == GAME_CHESS
    assert match.status == MATCH_WAITING_TXT
    assert match.started_at is None
    players = db.query(MatchPlayer).filter_by(match_id=match.id).all()
    assert [(p.seat, p.user_id, p.is_ai) for p in players] == \
        [(WHITE_SEAT, user.id, False)]


def test_create_match_unknown_user_error(db: Session) -> None:
    with pytest.raises(UserNotFoundError):
        create_chess_match(db, 999)


def test_join_match_seats_user_as_black_and_starts(db: Session) -> None:
    alice = create_user(db, "alice")
    bob = create_user(db, "bob")
    match = create_chess_match(db, alice.id)
    match = join_chess_match(db, match.id, bob.id)
    assert match.status == MATCH_IN_PROGRESS_TXT
    assert match.started_at is not None
    players = db.query(MatchPlayer).filter_by(match_id=match.id) \
        .order_by(MatchPlayer.seat).all()
    assert [(p.seat, p.user_id) for p in players] == \
        [(WHITE_SEAT, alice.id), (BLACK_SEAT, bob.id)]


def test_join_unknown_match_error(db: Session) -> None:
    bob = create_user(db, "bob")
    with pytest.raises(MatchNotFoundError):
        join_chess_match(db, 999, bob.id)


def test_join_own_match_error(db: Session) -> None:
    alice = create_user(db, "alice")
    match = create_chess_match(db, alice.id)
    with pytest.raises(AlreadyInMatchError):
        join_chess_match(db, match.id, alice.id)


def test_join_full_match_error(db: Session) -> None:
    alice = create_user(db, "alice")
    bob = create_user(db, "bob")
    carol = create_user(db, "carol")
    match = create_chess_match(db, alice.id)
    join_chess_match(db, match.id, bob.id)
    with pytest.raises(MatchNotJoinableError):
        join_chess_match(db, match.id, carol.id)


def test_join_parchis_match_error(db: Session) -> None:
    bob = create_user(db, "bob")
    match = create_match(db, GAME_PARCHIS)
    with pytest.raises(MatchNotJoinableError):
        join_chess_match(db, match.id, bob.id)


def test_join_unknown_user_error(db: Session) -> None:
    alice = create_user(db, "alice")
    match = create_chess_match(db, alice.id)
    with pytest.raises(UserNotFoundError):
        join_chess_match(db, match.id, 999)
