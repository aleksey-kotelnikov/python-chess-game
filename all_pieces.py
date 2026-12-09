from piece import Piece


class Pawn(Piece):
    """Пешка. Ходит на 1 клетку прямо (со старта — на 2), бьёт по диагонали."""
    letter = "P"
    DIRECTION = {'w': -1, 'b': 1}
    START_ROW = {'w': 6, 'b': 1}

    def is_valid_move(self, board, target_row, target_col):
        delta_row = target_row - self.row
        delta_col = target_col - self.col
        direction = self.DIRECTION[self.color]
        start_row = self.START_ROW[self.color]

        if (delta_col == 0 and delta_row == direction 
                and board.get(target_row, target_col) is None):
            return True
            
        if (delta_col == 0 and delta_row == 2 * direction 
                and self.row == start_row):
            if (board.get(target_row, target_col) is None 
                    and board.get(self.row + direction, self.col) is None):
                return True
                
        if abs(delta_col) == 1 and delta_row == direction:
            target_piece = board.get(target_row, target_col)
            if target_piece is not None:
                return True
            if board.en_passant_target == (target_row, target_col):
                return True
                
        return False


class Rook(Piece):
    """Ладья. Ходит по прямым линиям на любое расстояние."""
    letter = "R"

    def is_valid_move(self, board, target_row, target_col):
        if self.row != target_row and self.col != target_col:
            return False
        return board.is_path_clear(self.row, self.col, target_row, target_col)


class Knight(Piece):
    """Конь. Ходит буквой 'Г' и перепрыгивает фигуры."""
    letter = "N"

    def is_valid_move(self, board, target_row, target_col):
        delta_row = abs(target_row - self.row)
        delta_col = abs(target_col - self.col)
        return (delta_row, delta_col) in [(1, 2), (2, 1)]


class Bishop(Piece):
    """Слон. Ходит по диагоналям на любое расстояние."""
    letter = "B"

    def is_valid_move(self, board, target_row, target_col):
        if abs(target_row - self.row) != abs(target_col - self.col):
            return False
        return board.is_path_clear(self.row, self.col, target_row, target_col)


class Queen(Piece):
    """Ферзь. Ходит как ладья и слон вместе."""
    letter = "Q"

    def is_valid_move(self, board, target_row, target_col):
        straight = self.row == target_row or self.col == target_col
        diagonal = abs(target_row - self.row) == abs(target_col - self.col)
        if not (straight or diagonal):
            return False
        return board.is_path_clear(self.row, self.col, target_row, target_col)


class King(Piece):
    """Король. Ходит на 1 клетку или делает рокировку."""
    letter = "K"

    def is_valid_move(self, board, target_row, target_col):
        delta_row = abs(target_row - self.row)
        delta_col = abs(target_col - self.col)
        
        if delta_row <= 1 and delta_col <= 1:
            return True
            
        if delta_row == 0 and delta_col == 2:
            return board.can_castle(self.color, target_col)
            
        return False