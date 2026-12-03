from piece import Piece


class Pawn(Piece):
    """Пешка. Ходит прямо на 1 или 2 (первый ход) клетки, бьёт по диагонали."""
    letter = "P"
    DIRECTION = {'w': -1, 'b': 1}
    START_ROW = {'w': 6, 'b': 1}

    def is_valid_move(self, board, target_row, target_col):
        """Проверяет правила хода для пешки."""
        delta_row = target_row - self.row
        delta_col = target_col - self.col
        direction = self.DIRECTION[self.color]
        start_row = self.START_ROW[self.color]

        if (delta_col == 0 and delta_row == direction and board.get(target_row, target_col) is None):
            return True
        if (delta_col == 0 and delta_row == 2 * direction and self.row == start_row):
            if (board.get(target_row, target_col) is None and board.get(self.row + direction, self.col) is None):
                return True
        if (abs(delta_col) == 1 and delta_row == direction and board.get(target_row, target_col) is not None):
            return True
        return False


class Rook(Piece):
    """Ладья. Ходит по прямым линиям на любое расстояние."""
    letter = "R"

    def is_valid_move(self, board, target_row, target_col):
        """Проверяет правила хода для ладьи."""
        if self.row != target_row and self.col != target_col:
            return False
        return board.is_path_clear(self.row, self.col, target_row, target_col)


class Knight(Piece):
    """Конь. Ходит буквой 'Г' и перепрыгивает фигуры."""
    letter = "N"

    def is_valid_move(self, board, target_row, target_col):
        """Проверяет правила хода для коня."""
        delta_row = abs(target_row - self.row)
        delta_col = abs(target_col - self.col)
        return (delta_row, delta_col) in [(1, 2), (2, 1)]


class Bishop(Piece):
    """Слон. Ходит по диагоналям на любое расстояние."""
    letter = "B"

    def is_valid_move(self, board, target_row, target_col):
        """Проверяет правила хода для слона."""
        if abs(target_row - self.row) != abs(target_col - self.col):
            return False
        return board.is_path_clear(self.row, self.col, target_row, target_col)


class Queen(Piece):
    """Ферзь. Ходит как ладья и слон вместе."""
    letter = "Q"

    def is_valid_move(self, board, target_row, target_col):
        """Проверяет правила хода для ферзя."""
        straight = self.row == target_row or self.col == target_col
        diagonal = abs(target_row - self.row) == abs(target_col - self.col)
        if not (straight or diagonal):
            return False
        return board.is_path_clear(self.row, self.col, target_row, target_col)


class King(Piece):
    """Король. Ходит на 1 клетку в любом направлении."""
    letter = "K"

    def is_valid_move(self, board, target_row, target_col):
        """Проверяет правила хода для короля."""
        return max(abs(target_row - self.row), abs(target_col - self.col)) == 1