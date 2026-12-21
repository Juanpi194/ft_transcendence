"""Perft: count every position reachable in N moves and compare with known numbers.

If a single move is generated wrong (castling, en passant, pins, promotions),
the count does not match. Positions and numbers from
https://www.chessprogramming.org/Perft_Results
"""

import copy

import pytest

from app.games.chess.board import EMPTY, Board

START = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq -"
KIWIPETE = "r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq -"
POSITION_3 = "8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - -"
POSITION_4 = "r3k2r/Pppp1ppp/1b3nbN/nP6/BBP1P3/q4N2/Pp1P2PP/R2Q1RK1 w kq -"
POSITION_5 = "rnbq1k1r/pp1Pbppp/2p5/8/2B5/8/PPP1NnPP/RNBQK2R w KQ -"


def board_from_fen(fen: str) -> tuple[Board, bool]:
    placement, side, castling, en_passant = fen.split()[:4]
    board = Board()
    board.squares = []
    for rank in placement.split("/"):
        row = []
        for char in rank:
            row += [EMPTY] * int(char) if char.isdigit() else [char]
        board.squares.append(row)
    board.castling = set(castling) - {"-"}
    board.en_passant = None if en_passant == "-" else board._square_to_position(en_passant)
    return board, side == "w"


def legal_moves(board: Board, white: bool) -> list[str]:
    moves = []
    for row in range(8):
        for column in range(8):
            piece = board.squares[row][column]
            if piece == EMPTY or piece.isupper() != white:
                continue
            origin = board._position_to_square(row, column)
            for destination in board.legal_moves_from(origin):
                if piece.lower() == "p" and destination[1] in "18":
                    moves += [origin + destination + p for p in "qrbn"]
                else:
                    moves.append(origin + destination)
    return moves


def perft(board: Board, white: bool, depth: int) -> int:
    if depth == 0:
        return 1
    total = 0
    for move in legal_moves(board, white):
        child = copy.deepcopy(board)
        child.apply_move(move)
        total += perft(child, not white, depth - 1)
    return total


@pytest.mark.parametrize(("fen", "depth", "expected"), [
    (START, 1, 20),
    (START, 2, 400),
    (START, 3, 8902),
    (KIWIPETE, 1, 48),
    (KIWIPETE, 2, 2039),
    (POSITION_3, 1, 14),
    (POSITION_3, 2, 191),
    (POSITION_3, 3, 2812),
    (POSITION_4, 1, 6),
    (POSITION_4, 2, 264),
    (POSITION_5, 1, 44),
    (POSITION_5, 2, 1486),
])
def test_perft(fen: str, depth: int, expected: int) -> None:
    board, white = board_from_fen(fen)
    assert perft(board, white, depth) == expected
