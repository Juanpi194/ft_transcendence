#! /bin/python3
from app.games.chess.board import Board


def test_board_can_be_created() -> None:
	board = Board()
	# assert board is not None
	board.apply_moves(["e2e4", "e7e5"])
	print(board)

if __name__ == "__main__":
	test_board_can_be_created()
