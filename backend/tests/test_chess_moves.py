from app.games.chess.board import Board, EMPTY


def empty_board() -> Board:
	board = Board()
	board.squares = [[EMPTY] * 8 for _ in range(8)]
	return board


def place(board: Board, square: str, piece: str) -> None:
	row, column = board._square_to_position(square)
	board.squares[row][column] = piece


def moves(board: Board, square: str) -> set[str]:
	# A set, because the order of the moves does not matter.
	return set(board.moves_from(square))


# INITIAL POSITION

def test_empty_square_has_no_moves() -> None:
	assert Board().moves_from("e4") == []


def test_white_has_20_moves_at_start() -> None:
	board = Board()
	total = 0
	for letter in "abcdefgh":
		for rank in "12":
			total += len(board.moves_from(letter + rank))
	assert total == 20, "16 pawn moves and 4 knight moves."


def test_blocked_pieces_at_start() -> None:
	board = Board()
	for square in ("a1", "c1", "d1", "e1", "f1", "h1"):
		assert board.moves_from(square) == [], \
			f"The piece on {square} is surrounded by its own pieces."


# KNIGHT

def test_knight_at_start() -> None:
	assert moves(Board(), "g1") == {"f3", "h3"}


def test_knight_in_the_centre() -> None:
	board = empty_board()
	place(board, "d4", "N")
	assert moves(board, "d4") == {"b3", "b5", "c2", "c6",
								  "e2", "e6", "f3", "f5"}


def test_knight_in_the_corner() -> None:
	board = empty_board()
	place(board, "a1", "N")
	assert moves(board, "a1") == {"b3", "c2"}


def test_knight_captures_enemy_not_own() -> None:
	board = empty_board()
	place(board, "d4", "N")
	place(board, "e6", "p")
	place(board, "c6", "P")
	result = moves(board, "d4")
	assert "e6" in result, "It can capture the black pawn."
	assert "c6" not in result, "It cannot land on its own pawn."


# KING

def test_king_in_the_centre() -> None:
	board = empty_board()
	place(board, "e4", "K")
	assert moves(board, "e4") == {"d3", "d4", "d5", "e3",
								  "e5", "f3", "f4", "f5"}


# SLIDING PIECES

def test_rook_on_empty_board() -> None:
	board = empty_board()
	place(board, "a1", "R")
	result = moves(board, "a1")
	assert len(result) == 14
	assert "a8" in result and "h1" in result


def test_rook_stops_at_pieces() -> None:
	board = empty_board()
	place(board, "d4", "R")
	place(board, "d6", "p")
	place(board, "f4", "P")
	result = moves(board, "d4")
	assert "d5" in result and "d6" in result, "It reaches and captures d6."
	assert "d7" not in result, "It cannot jump over the pawn on d6."
	assert "e4" in result and "f4" not in result, \
		"It stops before its own pawn on f4."


def test_bishop_diagonals() -> None:
	board = empty_board()
	place(board, "c1", "B")
	assert moves(board, "c1") == {"b2", "a3", "d2", "e3", "f4", "g5", "h6"}


def test_queen_is_rook_plus_bishop() -> None:
	board = empty_board()
	place(board, "d4", "Q")
	assert len(moves(board, "d4")) == 27


# PAWN

def test_pawn_one_or_two_from_start() -> None:
	assert moves(Board(), "e2") == {"e3", "e4"}
	assert moves(Board(), "e7") == {"e6", "e5"}


def test_pawn_only_one_after_moving() -> None:
	board = Board()
	board.apply_move("e2e3")
	assert moves(board, "e3") == {"e4"}


def test_pawn_blocked() -> None:
	board = Board()
	board.apply_moves(["e2e4", "e7e5"])
	assert moves(board, "e4") == set(), "The black pawn blocks it."


def test_pawn_cannot_jump_two_over_a_piece() -> None:
	board = Board()
	place(board, "e3", "n")
	assert moves(board, "e2") == set()


def test_pawn_captures_diagonally() -> None:
	board = Board()
	board.apply_moves(["e2e4", "d7d5"])
	assert moves(board, "e4") == {"e5", "d5"}
	assert moves(board, "d5") == {"d4", "e4"}
