class Piece:
    """Базовый класс для всех шахматных фигур."""

    letter = "?"

    def __init__(self, color, row, col):
        """Инициализирует фигуру её цветом и координатами."""
        self.color = color
        self.row = row
        self.col = col

    def can_move(self, board, target_row, target_col):
        """Проверяет общие правила (границы доски, свои фигуры) и вызывает is_valid_move."""
        if not (0 <= target_row < 8 and 0 <= target_col < 8):
            return False
            
        target = board.get(target_row, target_col)
        if target is not None and target.color == self.color:
            return False
            
        return self.is_valid_move(board, target_row, target_col)

    def is_valid_move(self, board, target_row, target_col):
        """Заглушка для специфичных правил фигуры. Переопределяется в наследниках."""
        raise NotImplementedError