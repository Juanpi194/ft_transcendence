import copy

EMPTY = "."

KNIGHT_JUMPS = [(-2, -1), (-2, 1), (-1, -2), (-1, 2),
                (1, -2), (1, 2), (2, -1), (2, 1)]
ROOK_DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]
BISHOP_DIRECTIONS = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
KING_STEPS = ROOK_DIRECTIONS + BISHOP_DIRECTIONS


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
            self.squares[to_row][to_column] = piece
            self.squares[from_row][from_column] = "."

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
            if self._is_inside(one_ahead, to_column) and \
                    self._is_enemy(piece, self.squares[one_ahead][to_column]):
                positions.append((one_ahead, to_column))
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
        

