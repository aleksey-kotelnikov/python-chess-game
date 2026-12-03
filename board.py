from all_pieces import Pawn, Rook, Knight, Bishop, Queen, King


class Board:
    """Шахматная доска 8x8, управляет сеткой и фигурами."""

    def __init__(self):
        self.grid = [[None] * 8 for _ in range(8)]
        self._setup()

    def _setup(self):
        """Расставляет фигуры в начальную позицию."""
        order = [Rook, Knight, Bishop, Queen, King, Bishop, Knight, Rook]
        for col, piece_class in enumerate(order):
            self.grid[0][col] = piece_class('b', 0, col)
            self.grid[7][col] = piece_class('w', 7, col)
        for col in range(8):
            self.grid[1][col] = Pawn('b', 1, col)
            self.grid[6][col] = Pawn('w', 6, col)