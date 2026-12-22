from app.games.chess.board import Board
from tests.test_chess_attacks import empty_board, place


def castling_board() -> Board:
    board = empty_board()
    for square, piece in (("e1", "K"), ("a1", "R"), ("h1", "R"),
                          ("e8", "k"), ("a8", "r"), ("h8", "r")):
        place(board, square, piece)
    return board


def test_no_castling_at_start_because_pieces_are_in_the_way() -> None:
    board = Board()
    assert "g1" not in board.legal_moves_from("e1")
    assert "c1" not in board.legal_moves_from("e1")


def test_white_castles_kingside_in_a_real_game() -> None:
    board = Board()
    board.apply_moves(["e2e4", "e7e5", "g1f3", "b8c6", "f1c4", "g8f6"])
    assert "g1" in board.legal_moves_from("e1")
    board.apply_move("e1g1")
    assert board.piece_at("g1") == "K"
    assert board.piece_at("f1") == "R"
    assert board.piece_at("h1") == "."
    assert board.piece_at("e1") == "."


def test_white_castles_queenside() -> None:
    board = castling_board()
    assert "c1" in board.legal_moves_from("e1")
    board.apply_move("e1c1")
    assert board.piece_at("c1") == "K"
    assert board.piece_at("d1") == "R"
    assert board.piece_at("a1") == "."


def test_black_castles_both_sides() -> None:
    board = castling_board()
    assert {"g8", "c8"} <= set(board.legal_moves_from("e8"))
    board.apply_move("e8g8")
    assert board.piece_at("g8") == "k"
    assert board.piece_at("f8") == "r"


def test_no_castling_after_the_king_moved_and_came_back() -> None:
    board = castling_board()
    board.apply_moves(["e1e2", "e2e1"])
    assert "g1" not in board.legal_moves_from("e1")
    assert "c1" not in board.legal_moves_from("e1")


def test_moving_one_rook_only_loses_that_side() -> None:
    board = castling_board()
    board.apply_moves(["h1h2", "h2h1"])
    assert "g1" not in board.legal_moves_from("e1")
    assert "c1" in board.legal_moves_from("e1")


def test_rook_captured_loses_that_side() -> None:
    board = castling_board()
    place(board, "b2", "b")
    board.apply_move("b2a1")
    place(board, "a1", "R")
    assert "c1" not in board.legal_moves_from("e1"), "The rook on a1 is a new one."


def test_no_castling_out_of_check() -> None:
    board = castling_board()
    place(board, "e5", "r")
    assert "g1" not in board.legal_moves_from("e1")
    assert "c1" not in board.legal_moves_from("e1")


def test_no_castling_through_an_attacked_square() -> None:
    board = castling_board()
    place(board, "f5", "r")
    assert "g1" not in board.legal_moves_from("e1")
    assert "c1" in board.legal_moves_from("e1")


def test_no_castling_into_check() -> None:
    board = castling_board()
    place(board, "g5", "r")
    assert "g1" not in board.legal_moves_from("e1")


def test_queenside_castling_allowed_when_only_b1_is_attacked() -> None:
    board = castling_board()
    place(board, "b5", "r")
    assert "c1" in board.legal_moves_from("e1"), "The king never crosses b1."


def test_no_castling_with_a_piece_in_between() -> None:
    board = castling_board()
    place(board, "b1", "N")
    assert "c1" not in board.legal_moves_from("e1")


def test_queen_moving_e1_to_g1_does_not_move_the_rook() -> None:
    board = empty_board()
    place(board, "e1", "Q")
    place(board, "h1", "R")
    place(board, "a8", "K")
    place(board, "h8", "k")
    board.apply_move("e1g1")
    assert board.piece_at("h1") == "R"
    assert board.piece_at("f1") == "."
