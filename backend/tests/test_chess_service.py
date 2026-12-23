import pytest
from sqlalchemy.orm import Session

from app.models import Match, MatchMove, MatchPlayer
from app.core.constants import GAME_CHESS, GAME_PARCHIS, MATCH_WAITING_TXT, \
    MATCH_IN_PROGRESS_TXT, MATCH_FINISHED_TXT
from app.core.exceptions import UserNotFoundError, MatchNotFoundError, \
    MatchNotJoinableError, AlreadyInMatchError, NotInMatchError, \
    MatchNotInProgressError, NotYourTurnError
from app.games.chess.game import IllegalMoveError
from app.services.chess import create_chess_match, join_chess_match, \
    load_chess_game, play_chess_move, resign_chess_match, \
    WHITE_SEAT, BLACK_SEAT
from tests.helpers import create_user, create_match
from tests.test_chess_game import FOOLS_MATE, STALEMATE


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


def _started_match(db: Session) -> tuple[Match, int, int]:
    """A chess match in progress: returns it with the white and black ids."""
    white = create_user(db, "white")
    black = create_user(db, "black")
    match = create_chess_match(db, white.id)
    join_chess_match(db, match.id, black.id)
    return match, white.id, black.id


def _play(db: Session, match_id: int, white_id: int, black_id: int,
          moves: list[str]) -> None:
    for ply, move in enumerate(moves):
        play_chess_move(db, match_id, white_id if ply % 2 == 0 else black_id,
                        move)


def _placements(db: Session, match_id: int) -> dict[int, int | None]:
    players = db.query(MatchPlayer).filter_by(match_id=match_id)
    return {player.seat: player.placement for player in players}


def test_load_game_without_moves(db: Session) -> None:
    match, _, _ = _started_match(db)
    assert load_chess_game(db, match.id).moves == []


def test_play_saves_moves_in_order(db: Session) -> None:
    match, white, black = _started_match(db)
    _play(db, match.id, white, black, ["e2e4", "e7e5", "g1f3"])
    rows = db.query(MatchMove).filter_by(match_id=match.id) \
        .order_by(MatchMove.ply).all()
    assert [(row.ply, row.move) for row in rows] == \
        [(1, "e2e4"), (2, "e7e5"), (3, "g1f3")]
    game = load_chess_game(db, match.id)
    assert game.board.piece_at("f3") == "N"
    assert not game.white_to_move


def test_play_returns_the_game(db: Session) -> None:
    match, white, _ = _started_match(db)
    game = play_chess_move(db, match.id, white, "e2e4")
    assert game.moves == ["e2e4"]


def test_play_out_of_turn_error(db: Session) -> None:
    match, _, black = _started_match(db)
    with pytest.raises(NotYourTurnError):
        play_chess_move(db, match.id, black, "e7e5")


def test_play_by_outsider_error(db: Session) -> None:
    match, _, _ = _started_match(db)
    outsider = create_user(db, "outsider")
    with pytest.raises(NotInMatchError):
        play_chess_move(db, match.id, outsider.id, "e2e4")


def test_illegal_move_is_not_saved(db: Session) -> None:
    match, white, _ = _started_match(db)
    with pytest.raises(IllegalMoveError):
        play_chess_move(db, match.id, white, "e2e5")
    assert db.query(MatchMove).filter_by(match_id=match.id).count() == 0


def test_play_in_waiting_match_error(db: Session) -> None:
    alice = create_user(db, "alice")
    match = create_chess_match(db, alice.id)
    with pytest.raises(MatchNotInProgressError):
        play_chess_move(db, match.id, alice.id, "e2e4")


def test_play_unknown_match_error(db: Session) -> None:
    alice = create_user(db, "alice")
    with pytest.raises(MatchNotFoundError):
        play_chess_move(db, 999, alice.id, "e2e4")


def test_play_in_parchis_match_error(db: Session) -> None:
    alice = create_user(db, "alice")
    match = create_match(db, GAME_PARCHIS)
    with pytest.raises(MatchNotFoundError):
        play_chess_move(db, match.id, alice.id, "e2e4")


def test_checkmate_finishes_the_match(db: Session) -> None:
    match, white, black = _started_match(db)
    _play(db, match.id, white, black, FOOLS_MATE)
    db.refresh(match)
    assert match.status == MATCH_FINISHED_TXT
    assert match.finished_at is not None
    assert _placements(db, match.id) == {WHITE_SEAT: 2, BLACK_SEAT: 1}
    with pytest.raises(MatchNotInProgressError):
        play_chess_move(db, match.id, white, "a2a3")


def test_stalemate_is_a_draw(db: Session) -> None:
    match, white, black = _started_match(db)
    _play(db, match.id, white, black, STALEMATE)
    db.refresh(match)
    assert match.status == MATCH_FINISHED_TXT
    assert _placements(db, match.id) == {WHITE_SEAT: 1, BLACK_SEAT: 1}


def test_resign_gives_the_win_to_the_other(db: Session) -> None:
    match, white, _ = _started_match(db)
    match = resign_chess_match(db, match.id, white)
    assert match.status == MATCH_FINISHED_TXT
    assert match.finished_at is not None
    assert _placements(db, match.id) == {WHITE_SEAT: 2, BLACK_SEAT: 1}


def test_resign_finished_match_error(db: Session) -> None:
    match, white, black = _started_match(db)
    resign_chess_match(db, match.id, white)
    with pytest.raises(MatchNotInProgressError):
        resign_chess_match(db, match.id, black)


def test_resign_by_outsider_error(db: Session) -> None:
    match, _, _ = _started_match(db)
    outsider = create_user(db, "outsider")
    with pytest.raises(NotInMatchError):
        resign_chess_match(db, match.id, outsider.id)
