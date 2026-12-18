#! /bin/python3
from app.games.chess.board import Board


def test_board_can_be_created() -> None:
	board = Board()
	assert board is not None
