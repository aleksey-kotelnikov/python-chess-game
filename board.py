from all_pieces import Pawn, Rook, Knight, Bishop, Queen, King


class Board:
    """Шахматная доска 8x8, управляет сеткой и фигурами."""

    def __init__(self):
        self.grid = [[None] * 8 for _ in range(8)]
        self.en_passant_target = None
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
        """Безопасно возвращает фигуру по координатам."""
        if 0 <= row < 8 and 0 <= col < 8:
            return self.grid[row][col]
        return None

    def move(self, from_row, from_col, target_row, target_col):
        """Перемещает фигуру и обновляет состояние En passant."""
        piece = self.grid[from_row][from_col]
        
        if isinstance(piece, Pawn) and self.en_passant_target == (target_row, target_col):
            if piece.color == 'w':
                self.grid[target_row + 1][target_col] = None
            else:
                self.grid[target_row - 1][target_col] = None

        self.grid[from_row][from_col] = None
        self.grid[target_row][target_col] = piece
        piece.row, piece.col = target_row, target_col
        piece.has_moved = True

        if isinstance(piece, Pawn) and abs(target_row - from_row) == 2:
            self.en_passant_target = ((from_row + target_row) // 2, target_col)
        else:
            self.en_passant_target = None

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

    def is_promotion(self, row, col):
        """Проверяет, дошла ли пешка до края доски."""
        piece = self.get(row, col)
        return isinstance(piece, Pawn) and (row == 0 or row == 7)

    def promote(self, row, col, piece_class):
        """Превращает пешку в выбранную фигуру."""
        piece = self.get(row, col)
        if isinstance(piece, Pawn):
            new_piece = piece_class(piece.color, row, col)
            new_piece.has_moved = True
            self.grid[row][col] = new_piece

    def find_king(self, color):
        """Возвращает координаты короля указанного цвета."""
        for row in range(8):
            for col in range(8):
                piece = self.get(row, col)
                if isinstance(piece, King) and piece.color == color:
                    return row, col
        return None

    def is_square_attacked(self, row, col, by_color):
        """Проверяет, атакована ли клетка фигурами указанного цвета."""
        for r in range(8):
            for c in range(8):
                piece = self.get(r, c)
                if piece is not None and piece.color == by_color:
                    if piece.can_move(self, row, col):
                        return True
        return False

    def is_in_check(self, color):
        """Проверяет, находится ли король под шахом."""
        king_pos = self.find_king(color)
        if king_pos is None:
            return False
        enemy_color = 'b' if color == 'w' else 'w'
        return self.is_square_attacked(king_pos[0], king_pos[1], enemy_color)

    def would_leave_king_in_check(self, from_row, from_col, target_row, target_col):
        """Проверяет, окажется ли король под шахом после хода."""
        piece = self.get(from_row, from_col)
        color = piece.color
        captured = self.get(target_row, target_col)

        self.grid[target_row][target_col] = piece
        self.grid[from_row][from_col] = None
        old_row, old_col = piece.row, piece.col
        piece.row, piece.col = target_row, target_col

        in_check = self.is_in_check(color)

        self.grid[from_row][from_col] = piece
        self.grid[target_row][target_col] = captured
        piece.row, piece.col = old_row, old_col

        return in_check

    def has_legal_move(self, color):
        """Проверяет наличие хотя бы одного легального хода."""
        for r in range(8):
            for c in range(8):
                piece = self.get(r, c)
                if piece is not None and piece.color == color:
                    for tr in range(8):
                        for tc in range(8):
                            if piece.can_move(self, tr, tc):
                                if not self.would_leave_king_in_check(r, c, tr, tc):
                                    return True
        return False