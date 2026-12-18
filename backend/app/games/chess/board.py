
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
