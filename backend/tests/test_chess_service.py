import pytest
from sqlalchemy.orm import Session

from app.models import MatchPlayer
from app.core.constants import GAME_CHESS, MATCH_WAITING_TXT
from app.core.exceptions import UserNotFoundError
from app.services.chess import create_chess_match, WHITE_SEAT
from tests.helpers import create_user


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
