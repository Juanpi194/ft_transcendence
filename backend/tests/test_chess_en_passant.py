from app.games.chess.board import Board
from app.games.chess.game import Game
from tests.test_chess_attacks import empty_board, place


def test_white_captures_en_passant() -> None:
    board = Board()
    board.apply_moves(["e2e4", "a7a6", "e4e5", "d7d5"])
    assert "d6" in board.legal_moves_from("e5")
    board.apply_move("e5d6")
    assert board.piece_at("d6") == "P"
    assert board.piece_at("d5") == ".", "The captured pawn is removed."
    assert board.piece_at("e5") == "."


def test_black_captures_en_passant() -> None:
    board = Board()
    board.apply_moves(["a2a3", "d7d5", "a3a4", "d5d4", "e2e4"])
    assert "e3" in board.legal_moves_from("d4")
    board.apply_move("d4e3")
    assert board.piece_at("e3") == "p"
    assert board.piece_at("e4") == "."


def test_en_passant_only_right_after_the_double_step() -> None:
    board = Board()
    board.apply_moves(["e2e4", "a7a6", "e4e5", "d7d5", "h2h3", "h7h6"])
    assert "d6" not in board.legal_moves_from("e5")


def test_no_en_passant_after_two_single_steps() -> None:
    board = Board()
    board.apply_moves(["e2e4", "d7d6", "e4e5", "d6d5"])
    assert "d6" not in board.legal_moves_from("e5")


def test_cannot_capture_your_own_pawn_en_passant() -> None:
    board = Board()
    board.apply_move("e2e4")
    assert "e3" not in board.moves_from("d2")


def test_en_passant_that_exposes_the_king_is_illegal() -> None:
    board = empty_board()
    place(board, "a5", "K")
    place(board, "b5", "P")
    place(board, "c7", "p")
    place(board, "h5", "r")
    place(board, "h8", "k")
    board.apply_move("c7c5")
    assert set(board.legal_moves_from("b5")) == {"b6"}, \
        "Both pawns leave rank 5 and the rook would check the king."


def test_en_passant_through_the_game() -> None:
    game = Game.from_moves(["e2e4", "a7a6", "e4e5", "d7d5", "e5d6"])
    assert game.board.piece_at("d6") == "P"
    assert game.board.piece_at("d5") == "."
