import re
from app.games.chess.board import EMPTY, Board

MOVE_PATTERN = re.compile(r"[a-h][1-8][a-h][1-8][qrbn]?")


class IllegalMoveError(ValueError):
    pass


class Game:
    def __init__(self) -> None:
        self.board = Board()
        self.moves: list[str] = []

    @classmethod
    def from_moves(cls, moves: list[str]) -> "Game":
        game = cls()
        for move in moves:
            game.play(move)
        return game

    @property
    def white_to_move(self) -> bool:
        return len(self.moves) % 2 == 0

    def result(self) -> str | None:
        white = self.white_to_move
        if self.board.has_legal_moves(white):
            return None
        if self.board.in_check(white):
            return "black" if white else "white"
        return "draw"

    def play(self, move: str) -> None:
        if not MOVE_PATTERN.fullmatch(move):
            raise IllegalMoveError(f"'{move}' is not a move like e2e4 or e7e8q.")
        if self.result() is not None:
            raise IllegalMoveError("The game is over.")

        origin, destination = move[0:2], move[2:4]
        piece = self.board.piece_at(origin)
        if piece == EMPTY or piece.isupper() != self.white_to_move:
            raise IllegalMoveError(f"There is no piece of yours on {origin}.")
        if destination not in self.board.legal_moves_from(origin):
            raise IllegalMoveError(f"{move} is not a legal move.")

        promotes = piece.lower() == "p" and destination[1] in "18"
        if promotes and len(move) == 4:
            raise IllegalMoveError(f"{move} needs a promotion piece: q, r, b or n.")
        if not promotes and len(move) == 5:
            raise IllegalMoveError(f"{move} is not a promotion.")

        self.board.apply_move(move)
        self.moves.append(move)
