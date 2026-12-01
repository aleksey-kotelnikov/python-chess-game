class Piece:
    letter = "?"

    def __init__(self, color, row, col):
        self.color = color
        self.row = row
        self.col = col

    def can_move(self):
        pass

    def is_valid_move(self, board, target_row, target_col):
        raise NotImplementedError