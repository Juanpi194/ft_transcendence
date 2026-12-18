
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

	def piece_at(self, square : str) -> str:
		column = ord(square[0]) - ord("a")
		row = int(square[1]) 
		return self.squares[row][column]
