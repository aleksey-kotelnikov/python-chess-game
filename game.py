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

        self.board = Board()
        self.turn = 'w'
        self.selected = None
        self.running = True
        self.game_over = False
        self.game_over_text = ""
        self.promotion_pending = None
        self._update_window_caption()

    def _update_window_caption(self):
        """Обновляет заголовок окна."""
        if self.game_over:
            pg.display.set_caption(f"Шахматы — {self.game_over_text}")
        else:
            turn_text = "Белые" if self.turn == 'w' else "Чёрные"
            pg.display.set_caption(f"Шахматы — Ход: {turn_text}")

    def run(self):
        """Запускает главный игровой цикл."""
        while self.running:
            self.handle_events()
            self.draw()
        pg.quit()

    def handle_events(self):
        """Ловит клики мыши и закрытие окна."""
        for event in pg.event.get():
            if event.type == pg.QUIT:
                self.running = False
            elif event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                if self.promotion_pending is not None:
                    self._handle_promotion_click(*event.pos)
                elif not self.game_over:
                    self.on_click(*event.pos)

    def _handle_promotion_click(self, x, y):
        """Обрабатывает клик по меню выбора фигуры."""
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
        """Обрабатывает клики по доске."""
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
                self.board.move(from_row, from_col, clicked_row, clicked_col)
                
                if self.board.is_promotion(clicked_row, clicked_col):
                    self.promotion_pending = (clicked_row, clicked_col)
                else:
                    self.turn = 'b' if self.turn == 'w' else 'w'
                    self._update_game_state()
            
        self.selected = None

    def _update_game_state(self):
        """Проверяет, не наступил ли мат или пат."""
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
        """Отрисовывает всё окно."""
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
        """Рисует меню выбора фигуры."""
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
        """Рисует клетки и выделение."""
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
        """Рисует подсказки возможных ходов."""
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
        """Рисует все фигуры."""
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
        """Рисует панель справа."""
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

        hints = [
            "P — пешка", "R — ладья", "N — конь",
            "B — слон", "Q — ферзь", "K — король",
            "", "Клик — выбрать фигуру",
            "Клик — сделать ход",
        ]
        
        for i, line in enumerate(hints):
            surf = self.text_font.render(line, True, (200, 200, 200))
            self.screen.blit(surf, (x, 100 + i * 26))