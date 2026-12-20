from app.games.chess.board import Board, EMPTY


def empty_board() -> Board:
    board = Board()
    board.squares = [[EMPTY] * 8 for _ in range(8)]
    return board


def place(board: Board, square: str, piece: str) -> None:
    row, column = board._square_to_position(square)
    board.squares[row][column] = piece


# INITIAL POSITION

def test_nothing_attacks_the_centre_at_start() -> None:
    board = Board()
    for square in ("d4", "e4", "d5", "e5"):
        assert not board.is_attacked(square, True)
        assert not board.is_attacked(square, False)


def test_third_rank_is_attacked_by_white_only() -> None:
    board = Board()
    for letter in "abcdefgh":
        assert board.is_attacked(letter + "3", True)
        assert not board.is_attacked(letter + "3", False)


def test_sixth_rank_is_attacked_by_black_only() -> None:
    board = Board()
    for letter in "abcdefgh":
        assert board.is_attacked(letter + "6", False)
        assert not board.is_attacked(letter + "6", True)


# KNIGHT

def test_knight_attacks_its_jumps() -> None:
    board = empty_board()
    place(board, "d4", "N")
    for square in ("b3", "b5", "c2", "c6", "e2", "e6", "f3", "f5"):
        assert board.is_attacked(square, True), square
    assert not board.is_attacked("d5", True)
    assert not board.is_attacked("d4", True), "A piece does not attack its own square."


def test_knight_jumps_over_pieces() -> None:
    board = empty_board()
    place(board, "b1", "n")
    place(board, "b2", "P")
    place(board, "c2", "P")
    assert board.is_attacked("c3", False)


# KING

def test_king_attacks_adjacent_squares_only() -> None:
    board = empty_board()
    place(board, "e4", "k")
    for square in ("d3", "d4", "d5", "e3", "e5", "f3", "f4", "f5"):
        assert board.is_attacked(square, False), square
    assert not board.is_attacked("e6", False)
    assert not board.is_attacked("c4", False)


# ROOK AND QUEEN IN STRAIGHT LINES

def test_rook_attacks_along_rank_and_file() -> None:
    board = empty_board()
    place(board, "a1", "R")
    assert board.is_attacked("a8", True)
    assert board.is_attacked("h1", True)
    assert not board.is_attacked("b2", True), "A rook does not attack diagonally."


def test_rook_is_blocked_by_any_piece() -> None:
    board = empty_board()
    place(board, "a1", "R")
    place(board, "a4", "p")
    place(board, "d1", "P")
    assert board.is_attacked("a4", True), "The first piece in the line is attacked."
    assert not board.is_attacked("a5", True), "Squares behind an enemy are not attacked."
    assert board.is_attacked("d1", True), "It also defends its own pieces."
    assert not board.is_attacked("e1", True), "Squares behind a friend are not attacked."


def test_queen_attacks_in_straight_lines() -> None:
    board = empty_board()
    place(board, "d1", "q")
    assert board.is_attacked("d8", False)
    assert board.is_attacked("a1", False)


# BISHOP AND QUEEN IN DIAGONALS

def test_bishop_attacks_diagonals() -> None:
    board = empty_board()
    place(board, "c1", "B")
    assert board.is_attacked("h6", True)
    assert board.is_attacked("a3", True)
    assert not board.is_attacked("c2", True), "A bishop does not attack straight."


def test_bishop_is_blocked() -> None:
    board = empty_board()
    place(board, "c1", "B")
    place(board, "e3", "p")
    assert board.is_attacked("e3", True)
    assert not board.is_attacked("f4", True)


def test_queen_attacks_diagonals() -> None:
    board = empty_board()
    place(board, "h8", "Q")
    assert board.is_attacked("a1", True)


# PAWN

def test_white_pawn_attacks_diagonally_forward() -> None:
    board = empty_board()
    place(board, "e4", "P")
    assert board.is_attacked("d5", True)
    assert board.is_attacked("f5", True)
    assert not board.is_attacked("e5", True), "A pawn does not attack straight ahead."
    assert not board.is_attacked("d3", True), "A white pawn does not attack backwards."
    assert not board.is_attacked("f3", True)


def test_black_pawn_attacks_diagonally_forward() -> None:
    board = empty_board()
    place(board, "e5", "p")
    assert board.is_attacked("d4", False)
    assert board.is_attacked("f4", False)
    assert not board.is_attacked("e4", False)
    assert not board.is_attacked("d6", False), "A black pawn does not attack backwards."


def test_pawn_on_the_edge_does_not_wrap_around() -> None:
    board = empty_board()
    place(board, "a4", "P")
    assert board.is_attacked("b5", True)
    assert not board.is_attacked("h5", True)


# COLOURS

def test_pieces_only_attack_for_their_own_colour() -> None:
    board = empty_board()
    place(board, "g1", "N")
    assert board.is_attacked("f3", True)
    assert not board.is_attacked("f3", False)


def test_queen_gives_check_on_an_open_file() -> None:
    board = Board()
    place(board, "e2", EMPTY)
    place(board, "e5", "q")
    assert board.is_attacked("e1", False)
    place(board, "e3", "N")
    assert not board.is_attacked("e1", False)
