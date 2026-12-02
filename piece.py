class Piece:
    letter = "?"

    def __init__(self, color, row, col):
        self.color = color
        self.row = row
        self.col = col

    def can_move(self, board, target_row, target_col):
        if not (0 <= target_row < 8 and 0 <= target_col < 8):
            return False
            
        target = board.get(target_row, target_col)
        if target is not None and target.color == self.color:
            return False
            
        return self.is_valid_move(board, target_row, target_col)

    def is_valid_move(self, board, target_row, target_col):
        raise NotImplementedError