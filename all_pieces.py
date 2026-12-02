from piece import Piece


class Pawn(Piece):
    """Пешка. Ходит на 1 клетку прямо, бьёт по диагонали."""
    letter = "P"
    DIRECTION = {'w': -1, 'b': 1}
    START_ROW = {'w': 6, 'b': 1}

    def is_valid_move(self, board, target_row, target_col):
        """Проверяет правила хода для пешки."""
        pass


class Rook(Piece):
    """Ладья. Ходит по прямым линиям на любое расстояние."""
    letter = "R"

    def is_valid_move(self, board, target_row, target_col):
        """Проверяет правила хода для ладьи."""
        pass


class Knight(Piece):
    """Конь. Ходит буквой 'Г' и перепрыгивает фигуры."""
    letter = "N"

    def is_valid_move(self, board, target_row, target_col):
        """Проверяет правила хода для коня."""
        pass


class Bishop(Piece):
    """Слон. Ходит по диагоналям на любое расстояние."""
    letter = "B"

    def is_valid_move(self, board, target_row, target_col):
        """Проверяет правила хода для слона."""
        pass


class Queen(Piece):
    """Ферзь. Ходит как ладья и слон вместе."""
    letter = "Q"

    def is_valid_move(self, board, target_row, target_col):
        """Проверяет правила хода для ферзя."""
        pass


class King(Piece):
    """Король. Ходит на 1 клетку в любом направлении."""
    letter = "K"

    def is_valid_move(self, board, target_row, target_col):
        """Проверяет правила хода для короля."""
        pass