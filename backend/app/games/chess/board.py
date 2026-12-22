import copy

EMPTY = "."

KNIGHT_JUMPS = [(-2, -1), (-2, 1), (-1, -2), (-1, 2),
                (1, -2), (1, 2), (2, -1), (2, 1)]
ROOK_DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]
BISHOP_DIRECTIONS = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
KING_STEPS = ROOK_DIRECTIONS + BISHOP_DIRECTIONS

# right: (king from, king to, rook from, rook to, must be empty, must not be attacked)
CASTLINGS = {
    "K": ("e1", "g1", "h1", "f1", ("f1", "g1"), ("e1", "f1", "g1")),
    "Q": ("e1", "c1", "a1", "d1", ("b1", "c1", "d1"), ("e1", "d1", "c1")),
    "k": ("e8", "g8", "h8", "f8", ("f8", "g8"), ("e8", "f8", "g8")),
    "q": ("e8", "c8", "a8", "d8", ("b8", "c8", "d8"), ("e8", "d8", "c8")),
}
# Moving from or to one of these squares loses these castling rights.
CASTLING_SQUARES = {"e1": "KQ", "h1": "K", "a1": "Q", "e8": "kq", "h8": "k", "a8": "q"}


class Board:
    def __init__(self) -> None:
        self.squares = [
            ["r", "n", "b", "q", "k", "b", "n", "r"],
            ["p", "p", "p", "p", "p", "p", "p", "p"],
            [".", ".", ".", ".", ".", ".", ".", "."],
            [".", ".", ".", ".", ".", ".", ".", "."],
            [".", ".", ".", ".", ".", ".", ".", "."],
            [".", ".", ".", ".", ".", ".", ".", "."],
            ["P", "P", "P", "P", "P", "P", "P", "P"],
            ["R", "N", "B", "Q", "K", "B", "N", "R"],
        ]
        self.castling = {"K", "Q", "k", "q"}
        # Square a pawn just skipped with a double step: it can be captured there.
        self.en_passant: tuple[int, int] | None = None

    def __str__(self) -> str:
        lines = []
        for row in self.squares:
            lines.append(" ".join(row))
        return "\n".join(lines)

    def _square_to_position(self, square : str) -> tuple[int, int]:
        column = ord(square[0]) - ord("a")
        row = 8 - int(square[1])
        return row, column

    def _position_to_square(self, row: int, column: int) -> str:
        letter = chr(ord("a") + column)
        rank = 8 - row
        return letter + str(rank)

    def piece_at(self, square : str) -> str:
        row, column = self._square_to_position(square)
        return self.squares[row][column]

    def apply_move(self, move : str) -> None:
        piece = self.piece_at(move[0:2])
        from_row, from_column = self._square_to_position(move[0:2])
        to_row, to_column = self._square_to_position(move[2:4])
        if piece != ".":
            if piece.lower() == "p" and (to_row, to_column) == self.en_passant:
                self.squares[from_row][to_column] = EMPTY
            self.en_passant = None
            if piece.lower() == "p" and abs(to_row - from_row) == 2:
                self.en_passant = ((from_row + to_row) // 2, from_column)
            if len(move) == 5:
                piece = move[4].upper() if piece.isupper() else move[4]
            self.squares[to_row][to_column] = piece
            self.squares[from_row][from_column] = "."
            if piece.lower() == "k":
                for king_from, king_to, rook_from, rook_to, _, _ in CASTLINGS.values():
                    if move[0:4] == king_from + king_to:
                        self.apply_move(rook_from + rook_to)
            for square in (move[0:2], move[2:4]):
                self.castling -= set(CASTLING_SQUARES.get(square, ""))

    def apply_moves(self, moves: list[str]) -> None:
        for move in moves:
            self.apply_move(move)

    def moves_from(self, square: str) -> list[str]:
        piece = self.piece_at(square)
        if piece == EMPTY:
            return []
        row, column = self._square_to_position(square)
        kind = piece.lower()
        if kind == "n":
            positions = self._step_moves(row, column, KNIGHT_JUMPS)
        elif kind == "k":
            positions = self._step_moves(row, column, KING_STEPS)
            positions += self._castling_moves(row, column)
        elif kind == "r":
            positions = self._slide_moves(row, column, ROOK_DIRECTIONS)
        elif kind == "b":
            positions = self._slide_moves(row, column, BISHOP_DIRECTIONS)
        elif kind == "q":
            positions = self._slide_moves(row, column, KING_STEPS)
        else:
            positions = self._pawn_moves(row, column)
        return [self._position_to_square(r, c) for r, c in positions]

    def _is_inside(self, row: int, column: int) -> bool:
        return 0 <= row < 8 and 0 <= column < 8

    def _is_white(self, piece: str) -> bool:
        return piece.isupper()

    def _is_enemy(self, piece: str, other: str) -> bool:
        return other != EMPTY and self._is_white(piece) != self._is_white(other)

    def _step_moves(self, row: int, column: int,
                    steps: list[tuple[int, int]]) -> list[tuple[int, int]]:
        piece = self.squares[row][column]
        positions = []
        for row_step, column_step in steps:
            to_row = row + row_step
            to_column = column + column_step
            if not self._is_inside(to_row, to_column):
                continue
            target = self.squares[to_row][to_column]
            if target == EMPTY or self._is_enemy(piece, target):
                positions.append((to_row, to_column))
        return positions

    def _slide_moves(self, row: int, column: int,
                    directions: list[tuple[int, int]]) -> list[tuple[int, int]]:
        piece = self.squares[row][column]
        positions = []
        for row_step, column_step in directions:
            to_row = row + row_step
            to_column = column + column_step
            while self._is_inside(to_row, to_column):
                target = self.squares[to_row][to_column]
                if target == EMPTY:
                    positions.append((to_row, to_column))
                else:
                    if self._is_enemy(piece, target):
                        positions.append((to_row, to_column))
                    break
                to_row += row_step
                to_column += column_step
        return positions

    def _pawn_moves(self, row: int, column: int) -> list[tuple[int, int]]:
        piece = self.squares[row][column]
        if self._is_white(piece):
            forward = -1
            start_row = 6
        else:
            forward = 1
            start_row = 1
        positions = []

        one_ahead = row + forward
        if self._is_inside(one_ahead, column) and \
                self.squares[one_ahead][column] == EMPTY:
            positions.append((one_ahead, column))
            two_ahead = row + 2 * forward
            if row == start_row and self.squares[two_ahead][column] == EMPTY:
                positions.append((two_ahead, column))

        for column_step in (-1, 1):
            to_column = column + column_step
            if not self._is_inside(one_ahead, to_column):
                continue
            if self._is_enemy(piece, self.squares[one_ahead][to_column]):
                positions.append((one_ahead, to_column))
            elif (one_ahead, to_column) == self.en_passant and \
                    self._is_enemy(piece, self.squares[row][to_column]):
                positions.append((one_ahead, to_column))
        return positions

    def _castling_moves(self, row: int, column: int) -> list[tuple[int, int]]:
        white = self._is_white(self.squares[row][column])
        rook = "R" if white else "r"
        positions = []
        for right, (king_from, king_to, rook_from, _, empty, safe) in CASTLINGS.items():
            if right not in self.castling or right.isupper() != white:
                continue
            if self._position_to_square(row, column) != king_from:
                continue
            if self.piece_at(rook_from) != rook:
                continue
            if any(self.piece_at(square) != EMPTY for square in empty):
                continue
            if any(self.is_attacked(square, not white) for square in safe):
                continue
            positions.append(self._square_to_position(king_to))
        return positions

    def _step_attack(self, row: int, column: int,
                    steps: list[tuple[int, int]],
                    attackers: tuple[str, ...]) -> bool:
        for row_step, column_step in steps:
            r = row + row_step
            c = column + column_step
            if self._is_inside(r, c) and self.squares[r][c] in attackers:
                return True
        return False

    def _slide_attack(self, row: int, column: int,
                    directions: list[tuple[int, int]],
                    attackers: tuple[str, ...]) -> bool:
        for row_step, column_step in directions:
            r = row + row_step
            c = column + column_step
            while self._is_inside(r, c):
                piece = self.squares[r][c]
                if piece != EMPTY:
                    if piece in attackers:
                        return True
                    break
                r += row_step
                c += column_step
        return False

    def is_attacked(self, pos : str, by_white : bool) -> bool:
        row, col = self._square_to_position(pos)
        if by_white:
            pawn_steps = [(1, -1), (1, 1)]
            knight, king, pawn = ("N",), ("K",), ("P",)
            straight, diagonal = ("R", "Q"), ("B", "Q")
        else:
            pawn_steps = [(-1, -1), (-1, 1)]
            knight, king, pawn = ("n",), ("k",), ("p",)
            straight, diagonal = ("r", "q"), ("b", "q")
        return (self._step_attack(row, col, KNIGHT_JUMPS, knight)
                or self._step_attack(row, col, KING_STEPS, king)
                or self._slide_attack(row, col, ROOK_DIRECTIONS, straight)
                or self._slide_attack(row, col, BISHOP_DIRECTIONS, diagonal)
                or self._step_attack(row, col, pawn_steps, pawn))

    def _find_king(self, white : bool) -> tuple[int, int]:
        for i in range(8):
            for j in range(8):
                if self.squares[i][j] == "K" and white : return i, j
                if self.squares[i][j] == "k" and not white : return i, j

    def in_check(self, white: bool) -> bool:
        row, column = self._find_king(white)
        square = self._position_to_square(row, column)
        return self.is_attacked(square, not white)

    def legal_moves_from(self, square : str) -> list[str]:
        piece = self.piece_at(square)
        moves = []
        if piece == EMPTY:
            return moves
        white = self._is_white(piece)
        for destination in self.moves_from(square):
            board = copy.deepcopy(self)
            board.apply_move(square + destination)
            if not board.in_check(white):
                moves.append(destination)
        return moves

    def has_legal_moves(self, white: bool) -> bool:
        for row in range(8):
            for column in range(8):
                piece = self.squares[row][column]
                if piece == EMPTY or self._is_white(piece) != white:
                    continue
                if self.legal_moves_from(self._position_to_square(row, column)):
                    return True
        return False

    def is_checkmate(self, white: bool) -> bool:
        return self.in_check(white) and not self.has_legal_moves(white)

    def is_stalemate(self, white: bool) -> bool:
        return not self.in_check(white) and not self.has_legal_moves(white)
