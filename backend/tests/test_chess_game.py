import pytest

from app.games.chess.game import Game, IllegalMoveError
from tests.test_chess_attacks import empty_board, place

FOOLS_MATE = ["f2f3", "e7e5", "g2g4", "d8h4"]
# Sam Loyd's shortest stalemate: black is not in check but cannot move.
STALEMATE = ["e2e3", "a7a5", "d1h5", "a8a6", "h5a5", "h7h5", "h2h4", "a6h6",
             "a5c7", "f7f6", "c7d7", "e8f7", "d7b7", "d8d3", "b7b8", "d3h7",
             "b8c8", "f7g6", "c8e6"]


def test_new_game() -> None:
    game = Game()
    assert game.moves == []
    assert game.white_to_move
    assert game.result() is None


def test_turns_alternate() -> None:
    game = Game()
    game.play("e2e4")
    assert not game.white_to_move
    game.play("e7e5")
    assert game.white_to_move
    assert game.moves == ["e2e4", "e7e5"]
    assert game.board.piece_at("e4") == "P"


@pytest.mark.parametrize("move", ["", "e2", "e2e9", "i2i4", "E2E4", "e2e4x", "e2e4k"])
def test_badly_written_moves_are_rejected(move: str) -> None:
    with pytest.raises(IllegalMoveError):
        Game().play(move)


def test_cannot_move_the_other_colour() -> None:
    with pytest.raises(IllegalMoveError):
        Game().play("e7e5")


def test_cannot_move_from_an_empty_square() -> None:
    with pytest.raises(IllegalMoveError):
        Game().play("e4e5")


def test_cannot_play_an_illegal_move() -> None:
    with pytest.raises(IllegalMoveError):
        Game().play("e2e5")


def test_cannot_leave_your_king_in_check() -> None:
    game = Game.from_moves(["e2e4", "f7f6", "d1h5"])
    with pytest.raises(IllegalMoveError):
        game.play("a7a6")


def test_rejected_move_changes_nothing() -> None:
    game = Game.from_moves(["e2e4"])
    before = [row[:] for row in game.board.squares]
    with pytest.raises(IllegalMoveError):
        game.play("e7e4")
    assert game.moves == ["e2e4"]
    assert game.board.squares == before
    assert not game.white_to_move


def test_castling_through_the_game() -> None:
    game = Game.from_moves(["e2e4", "e7e5", "g1f3", "b8c6", "f1c4", "g8f6", "e1g1"])
    assert game.board.piece_at("g1") == "K"
    assert game.board.piece_at("f1") == "R"


def test_checkmate_ends_the_game() -> None:
    game = Game.from_moves(FOOLS_MATE)
    assert game.result() == "black"
    with pytest.raises(IllegalMoveError):
        game.play("a2a3")


def test_stalemate_is_a_draw() -> None:
    game = Game.from_moves(STALEMATE)
    assert not game.board.in_check(False)
    assert game.result() == "draw"


def test_from_moves_rejects_a_corrupt_list() -> None:
    with pytest.raises(IllegalMoveError):
        Game.from_moves(["e2e4", "e2e4"])


def promotion_game() -> Game:
    game = Game()
    game.board = empty_board()
    place(game.board, "a7", "P")
    place(game.board, "e1", "K")
    place(game.board, "h8", "k")
    return game


def test_promotion_to_queen() -> None:
    game = promotion_game()
    game.play("a7a8q")
    assert game.board.piece_at("a8") == "Q"
    assert game.board.piece_at("a7") == "."


def test_promotion_to_knight() -> None:
    game = promotion_game()
    game.play("a7a8n")
    assert game.board.piece_at("a8") == "N"


def test_promotion_needs_a_piece() -> None:
    with pytest.raises(IllegalMoveError):
        promotion_game().play("a7a8")


def test_promotion_letter_only_for_promotions() -> None:
    with pytest.raises(IllegalMoveError):
        Game().play("e2e4q")
