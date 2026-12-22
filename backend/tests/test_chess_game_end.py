from app.games.chess.board import Board
from tests.test_chess_attacks import empty_board, place


def test_start_position_is_not_over() -> None:
    board = Board()
    for white in (True, False):
        assert board.has_legal_moves(white)
        assert not board.is_checkmate(white)
        assert not board.is_stalemate(white)


def test_fools_mate() -> None:
    board = Board()
    board.apply_moves(["f2f3", "e7e5", "g2g4", "d8h4"])
    assert board.is_checkmate(True)
    assert not board.is_stalemate(True)
    assert not board.is_checkmate(False)


def test_check_that_can_be_blocked_is_not_mate() -> None:
    board = Board()
    board.apply_moves(["e2e4", "f7f6", "d1h5"])
    assert board.in_check(False)
    assert not board.is_checkmate(False)


def test_back_rank_mate() -> None:
    board = empty_board()
    place(board, "g8", "k")
    place(board, "f7", "p")
    place(board, "g7", "p")
    place(board, "h7", "p")
    place(board, "a8", "R")
    place(board, "a1", "K")
    assert board.is_checkmate(False)


def test_stalemate() -> None:
    board = empty_board()
    place(board, "a8", "k")
    place(board, "b6", "Q")
    place(board, "h1", "K")
    assert not board.in_check(False)
    assert board.is_stalemate(False)
    assert not board.is_checkmate(False)
