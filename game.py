import pygame as pg
from constants import *
from board import Board
from all_pieces import Queen, Rook, Bishop, Knight


class Game:
    """Главный класс игры, управляет окном Pygame и игровым циклом."""

    def __init__(self):
        """Инициализирует окно, шрифты и переменные игры."""
        pg.init()
        self.screen = pg.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        
        self.piece_font = pg.font.SysFont("arial", 40, bold=True)
        self.text_font = pg.font.SysFont("arial", 22)
        self.history_font = pg.font.SysFont("arial", 18)

        self.board = Board()
        self.turn = 'w'
        self.selected = None
        self.running = True
        self.game_over = False
        self.game_over_text = ""
        self.promotion_pending = None
        self.move_history = []
        self._update_window_caption()

    def _get_notation(self, from_row, from_col, target_row, target_col, is_capture):
        """Генерирует шахматную нотацию хода (например, e2-e4)."""
        files = "abcdefgh"
        from_sq = f"{files[from_col]}{8 - from_row}"
        to_sq = f"{files[target_col]}{8 - target_row}"
        sep = "x" if is_capture else "-"
        return f"{from_sq}{sep}{to_sq}"

    def _update_window_caption(self):
        if self.game_over:
            pg.display.set_caption(f"Шахматы — {self.game_over_text}")
        else:
            turn_text = "Белые" if self.turn == 'w' else "Чёрные"
            pg.display.set_caption(f"Шахматы — Ход: {turn_text}")

    def run(self):
        while self.running:
            self.handle_events()
            self.draw()
        pg.quit()

    def handle_events(self):
        for event in pg.event.get():
            if event.type == pg.QUIT:
                self.running = False
            elif event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                if self.promotion_pending is not None:
                    self._handle_promotion_click(*event.pos)
                elif not self.game_over:
                    self.on_click(*event.pos)

    def _handle_promotion_click(self, x, y):
        row, col = self.promotion_pending
        start_x = BOARD_SIZE // 2 - 200
        start_y = BOARD_SIZE // 2 - 50
        choices = [Queen, Rook, Bishop, Knight]
        
        for i, piece_class in enumerate(choices):
            rect = pg.Rect(start_x + i * 100, start_y, 90, 90)
            if rect.collidepoint(x, y):
                self.board.promote(row, col, piece_class)
                self.promotion_pending = None
                self.turn = 'b' if self.turn == 'w' else 'w'
                self._update_game_state()
                break

    def on_click(self, x, y):
        if x >= BOARD_SIZE:
            return
            
        clicked_col, clicked_row = x // CELL_SIZE, y // CELL_SIZE
        clicked = self.board.get(clicked_row, clicked_col)

        if self.selected is None:
            if clicked is not None and clicked.color == self.turn:
                self.selected = (clicked_row, clicked_col)
            return

        from_row, from_col = self.selected
        mover = self.board.get(from_row, from_col)

        if clicked is not None and clicked.color == self.turn:
            self.selected = (clicked_row, clicked_col)
            return

        if mover.can_move(self.board, clicked_row, clicked_col):
            if not self.board.would_leave_king_in_check(from_row, from_col, clicked_row, clicked_col):
                is_capture = clicked is not None or self.board.en_passant_target == (clicked_row, clicked_col)
                notation = self._get_notation(from_row, from_col, clicked_row, clicked_col, is_capture)
                
                self.board.move(from_row, from_col, clicked_row, clicked_col)
                self.move_history.append(notation)
                
                if self.board.is_promotion(clicked_row, clicked_col):
                    self.promotion_pending = (clicked_row, clicked_col)
                else:
                    self.turn = 'b' if self.turn == 'w' else 'w'
                    self._update_game_state()
            
        self.selected = None

    def _update_game_state(self):
        in_check = self.board.is_in_check(self.turn)
        has_moves = self.board.has_legal_move(self.turn)

        if not has_moves:
            self.game_over = True
            if in_check:
                winner = "Чёрные" if self.turn == 'w' else "Белые"
                self.game_over_text = f"Мат! Победили {winner}"
            else:
                self.game_over_text = "Пат! Ничья"
        elif in_check:
            self.game_over_text = "Шах!"
        else:
            self.game_over_text = ""

        self._update_window_caption()

    def draw(self):
        self.screen.fill((30, 30, 30))
        self._draw_board()
        
        if self.selected is not None:
            self._draw_hints()
            
        self._draw_pieces()
        self._draw_sidebar()
        
        if self.promotion_pending is not None:
            self._draw_promotion_menu()
            
        pg.display.flip()

    def _draw_promotion_menu(self):
        start_x = BOARD_SIZE // 2 - 200
        start_y = BOARD_SIZE // 2 - 50
        
        overlay = pg.Surface((BOARD_SIZE, BOARD_SIZE))
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
        choices = [Queen, Rook, Bishop, Knight]
        for i, piece_class in enumerate(choices):
            rect = pg.Rect(start_x + i * 100, start_y, 90, 90)
            pg.draw.rect(self.screen, (200, 200, 200), rect)
            pg.draw.rect(self.screen, PIECE_BORDER, rect, 3)
            
            label = self.piece_font.render(piece_class.letter, True, (0, 0, 0))
            self.screen.blit(label, label.get_rect(center=rect.center))

    def _draw_board(self):
        for row in range(8):
            for col in range(8):
                square_color = LIGHT if (row + col) % 2 == 0 else DARK
                pg.draw.rect(self.screen, square_color,
                             (col * CELL_SIZE, row * CELL_SIZE, CELL_SIZE, CELL_SIZE))
                             
        if self.selected is not None:
            row, col = self.selected
            pg.draw.rect(self.screen, SELECT,
                         (col * CELL_SIZE, row * CELL_SIZE, CELL_SIZE, CELL_SIZE), 4)

    def _draw_hints(self):
        from_row, from_col = self.selected
        piece = self.board.get(from_row, from_col)
        
        if piece is None:
            return

        for row in range(8):
            for col in range(8):
                if piece.can_move(self.board, row, col):
                    if not self.board.would_leave_king_in_check(from_row, from_col, row, col):
                        center_x = col * CELL_SIZE + CELL_SIZE // 2
                        center_y = row * CELL_SIZE + CELL_SIZE // 2

                        if self.board.get(row, col) is None:
                            pg.draw.circle(self.screen, HINT_EMPTY, (center_x, center_y), 12)
                        else:
                            pg.draw.circle(self.screen, HINT_CAPTURE, (center_x, center_y), CELL_SIZE // 2 - 6, 4)

    def _draw_pieces(self):
        for row in range(8):
            for col in range(8):
                piece = self.board.get(row, col)
                if piece is None:
                    continue
                
                center_x = col * CELL_SIZE + CELL_SIZE // 2
                center_y = row * CELL_SIZE + CELL_SIZE // 2
                radius = CELL_SIZE // 2 - 6

                fill_color = (250, 250, 250) if piece.color == 'w' else (25, 25, 25)
                text_color = (0, 0, 0) if piece.color == 'w' else (255, 255, 255)

                pg.draw.circle(self.screen, fill_color, (center_x, center_y), radius)
                pg.draw.circle(self.screen, PIECE_BORDER, (center_x, center_y), radius, 4)

                label = self.piece_font.render(piece.letter, True, text_color)
                self.screen.blit(label, label.get_rect(center=(center_x, center_y)))

    def _draw_sidebar(self):
        x = BOARD_SIZE + 20
        turn_text = "Белые" if self.turn == 'w' else "Чёрные"
        
        self.screen.blit(
            self.text_font.render(f"Ход: {turn_text}", True, (255, 255, 255)),
            (x, 20)
        )
        
        if self.game_over_text:
            color = (255, 100, 100) if "Мат" in self.game_over_text else (255, 200, 100)
            self.screen.blit(
                self.text_font.render(self.game_over_text, True, color),
                (x, 50)
            )

        y_offset = 100
        for i in range(0, len(self.move_history), 2):
            move_num = i // 2 + 1
            white_move = self.move_history[i]
            black_move = self.move_history[i+1] if i+1 < len(self.move_history) else ""
            
            line = f"{move_num}. {white_move} {black_move}"
            surf = self.history_font.render(line, True, (200, 200, 200))
            self.screen.blit(surf, (x, y_offset))
            y_offset += 24

        hints = [
            "Клик — выбрать фигуру",
            "Клик — сделать ход",
        ]
        
        hints_y = max(y_offset + 20, 400)
        for i, line in enumerate(hints):
            surf = self.text_font.render(line, True, (200, 200, 200))
            self.screen.blit(surf, (x, hints_y + i * 26))