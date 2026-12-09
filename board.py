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

    def get(self, row, col):
        """Безопасно возвращает фигуру по координатам (или None)."""
        if 0 <= row < 8 and 0 <= col < 8:
            return self.grid[row][col]
        return None

    def move(self, from_row, from_col, target_row, target_col):
        """Перемещает фигуру по доске."""
        piece = self.grid[from_row][from_col]
        self.grid[from_row][from_col] = None
        self.grid[target_row][target_col] = piece
        piece.row, piece.col = target_row, target_col

    def is_path_clear(self, from_row, from_col, target_row, target_col):
        """Проверяет, что на пути между клетками нет других фигур."""
        step_row = (target_row > from_row) - (target_row < from_row)
        step_col = (target_col > from_col) - (target_col < from_col)
        row, col = from_row + step_row, from_col + step_col
        while (row, col) != (target_row, target_col):
            if self.grid[row][col] is not None:
                return False
            row += step_row
            col += step_col
        return True

    def _check_promotion(self, row, col):
        """Превращает пешку в ферзя при достижении последней горизонтали."""
        piece = self.get(row, col)
        if isinstance(piece, Pawn) and (row == 0 or row == 7):
            self.grid[row][col] = Queen(piece.color, row, col)