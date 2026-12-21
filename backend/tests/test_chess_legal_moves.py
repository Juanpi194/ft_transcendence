from app.games.chess.board import Board
from tests.test_chess_attacks import empty_board, place


def legal(board: Board, square: str) -> set[str]:
    return set(board.legal_moves_from(square))


def test_empty_square_has_no_legal_moves() -> None:
    assert Board().legal_moves_from("e4") == []


def test_start_position_moves_are_all_legal() -> None:
    board = Board()
    assert legal(board, "g1") == {"f3", "h3"}
    assert legal(board, "e2") == {"e3", "e4"}
    assert legal(board, "b8") == {"a6", "c6"}


def test_pinned_piece_cannot_move() -> None:
    board = Board()
    board.apply_moves(["e2e4", "d7d6", "f1b5", "b8d7"])
    assert board.moves_from("d7") != []
    assert legal(board, "d7") == set()


def test_pinned_piece_can_move_along_the_pin() -> None:
    board = empty_board()
    place(board, "e1", "K")
    place(board, "e4", "R")
    place(board, "e8", "r")
    assert legal(board, "e4") == {"e2", "e3", "e5", "e6", "e7", "e8"}


def test_in_check_only_moves_that_stop_it_are_legal() -> None:
    board = Board()
    board.apply_moves(["e2e4", "f7f6", "d1h5"])
    assert legal(board, "g7") == {"g6"}, "Only blocking on g6 stops the check."
    assert legal(board, "a7") == set()


def test_capturing_the_checking_piece_is_legal() -> None:
    board = empty_board()
    place(board, "e1", "K")
    place(board, "e5", "r")
    place(board, "c7", "B")
    assert legal(board, "c7") == {"e5"}


def test_king_cannot_move_into_check() -> None:
    board = empty_board()
    place(board, "e1", "K")
    place(board, "d8", "r")
    assert legal(board, "e1") == {"e2", "f1", "f2"}


def test_king_cannot_capture_a_defended_piece() -> None:
    board = empty_board()
    place(board, "e1", "K")
    place(board, "e2", "q")
    place(board, "e3", "r")
    assert "e2" not in legal(board, "e1")


def test_king_can_capture_an_undefended_piece() -> None:
    board = empty_board()
    place(board, "e1", "K")
    place(board, "e2", "q")
    place(board, "a8", "k")
    assert legal(board, "e1") == {"e2"}


def test_legal_moves_do_not_change_the_board() -> None:
    board = Board()
    board.apply_moves(["e2e4", "e7e5"])
    before = [row[:] for row in board.squares]
    board.legal_moves_from("d1")
    assert board.squares == before
