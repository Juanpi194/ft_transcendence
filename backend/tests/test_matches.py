"""
The matches tables have no services yet: these tests check the rules
that the database itself guarantees.
"""
import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Match, MatchPlayer, MatchMove
from app.core.constants import GAME_CHESS, GAME_PARCHIS, MATCH_WAITING_TXT, \
    MAX_SEATS
from tests.helpers import create_user, create_match


def _add_and_expect_error(db: Session, row: object) -> None:
    db.add(row)
    with pytest.raises(IntegrityError):
        db.commit()
    db.rollback()


def test_new_match_is_waiting(db: Session) -> None:
    match = create_match(db, GAME_CHESS)
    db.refresh(match)
    assert match.status == MATCH_WAITING_TXT, \
        f"A new match should be '{MATCH_WAITING_TXT}'."


def test_unknown_game_error(db: Session) -> None:
    _add_and_expect_error(db, Match(game="pong"))


def test_unknown_status_error(db: Session) -> None:
    _add_and_expect_error(db, Match(game=GAME_CHESS, status="paused"))


def test_four_players_parchis(db: Session) -> None:
    match = create_match(db, GAME_PARCHIS)
    for seat in range(MAX_SEATS):
        user = create_user(db, f"user_{seat}")
        db.add(MatchPlayer(match_id=match.id, seat=seat, user_id=user.id))
    db.commit()
    assert db.query(MatchPlayer).filter_by(match_id=match.id).count() == 4


def test_seat_out_of_range_error(db: Session) -> None:
    match = create_match(db, GAME_PARCHIS)
    user = create_user(db, "user")
    _add_and_expect_error(db, MatchPlayer(match_id=match.id, seat=MAX_SEATS,
                                          user_id=user.id))


def test_same_seat_twice_error(db: Session) -> None:
    match = create_match(db, GAME_CHESS)
    user_1 = create_user(db, "user_1")
    user_2 = create_user(db, "user_2")
    db.add(MatchPlayer(match_id=match.id, seat=0, user_id=user_1.id))
    db.commit()
    _add_and_expect_error(db, MatchPlayer(match_id=match.id, seat=0,
                                          user_id=user_2.id))


def test_same_user_twice_error(db: Session) -> None:
    match = create_match(db, GAME_CHESS)
    user = create_user(db, "user")
    db.add(MatchPlayer(match_id=match.id, seat=0, user_id=user.id))
    db.commit()
    _add_and_expect_error(db, MatchPlayer(match_id=match.id, seat=1,
                                          user_id=user.id))


def test_against_ai(db: Session) -> None:
    match = create_match(db, GAME_CHESS)
    user = create_user(db, "user")
    db.add(MatchPlayer(match_id=match.id, seat=0, user_id=user.id))
    db.add(MatchPlayer(match_id=match.id, seat=1, is_ai=True))
    db.commit()


def test_ai_with_user_error(db: Session) -> None:
    match = create_match(db, GAME_CHESS)
    user = create_user(db, "user")
    _add_and_expect_error(db, MatchPlayer(match_id=match.id, seat=1,
                                          user_id=user.id, is_ai=True))


def test_placement_must_be_positive(db: Session) -> None:
    match = create_match(db, GAME_CHESS)
    user = create_user(db, "user")
    _add_and_expect_error(db, MatchPlayer(match_id=match.id, seat=0,
                                          user_id=user.id, placement=0))


def test_deleted_user_keeps_match(db: Session) -> None:
    match = create_match(db, GAME_CHESS)
    user_1 = create_user(db, "user_1")
    user_2 = create_user(db, "user_2")
    db.add(MatchPlayer(match_id=match.id, seat=0, user_id=user_1.id))
    db.add(MatchPlayer(match_id=match.id, seat=1, user_id=user_2.id))
    db.commit()
    db.delete(user_1)
    db.commit()
    seat_0 = db.get(MatchPlayer, (match.id, 0))
    assert seat_0 is not None and seat_0.user_id is None, \
        "The seat should stay, without user, after deleting the account."
    assert db.get(MatchPlayer, (match.id, 1)) is not None, \
        "The other player's seat should not be affected."


def test_moves_are_saved_in_order(db: Session) -> None:
    match = create_match(db, GAME_CHESS)
    for ply, move in enumerate(["e2e4", "e7e5", "g1f3"], start=1):
        db.add(MatchMove(match_id=match.id, ply=ply, move=move))
    db.commit()
    moves = [row.move for row in db.query(MatchMove)
             .filter_by(match_id=match.id).order_by(MatchMove.ply)]
    assert moves == ["e2e4", "e7e5", "g1f3"]


def test_same_ply_twice_error(db: Session) -> None:
    match = create_match(db, GAME_CHESS)
    db.add(MatchMove(match_id=match.id, ply=1, move="e2e4"))
    db.commit()
    _add_and_expect_error(db, MatchMove(match_id=match.id, ply=1,
                                        move="d2d4"))


def test_ply_zero_error(db: Session) -> None:
    match = create_match(db, GAME_CHESS)
    _add_and_expect_error(db, MatchMove(match_id=match.id, ply=0,
                                        move="e2e4"))


def test_move_of_unknown_match_error(db: Session) -> None:
    _add_and_expect_error(db, MatchMove(match_id=999, ply=1, move="e2e4"))


def test_deleting_match_deletes_its_moves(db: Session) -> None:
    match = create_match(db, GAME_CHESS)
    db.add(MatchMove(match_id=match.id, ply=1, move="e2e4"))
    db.commit()
    db.delete(match)
    db.commit()
    assert db.query(MatchMove).count() == 0
