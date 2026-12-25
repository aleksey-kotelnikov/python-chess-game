import pygame as pg
import copy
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
        self.title_font = pg.font.SysFont("arial", 36, bold=True)

        self.piece_images = self._load_piece_images()

        self.running = True
        self.state = "menu"
        self.time_buttons = []
        self.animation = None
        self.menu_button_rect = None
        self._setup_menu()
        self._init_board()

    def _load_piece_images(self):
        """Загружает и масштабирует спрайты фигур."""
        letters = {'K': 'K', 'Q': 'Q', 'R': 'R', 'B': 'B', 'N': 'N', 'P': 'P'}
        images = {}
        for color in ('w', 'b'):
            for letter in letters:
                path = f"{PIECE_IMAGES_PATH}/{color}{letter}.png"
                img = pg.image.load(path).convert_alpha()
                img = pg.transform.smoothscale(img, (CELL_SIZE - 12, CELL_SIZE - 12))
                images[f"{color}{letter}"] = img
        return images

    def _get_piece_image(self, piece):
        """Возвращает картинку для фигуры (по цвету и букве)."""
        key = f"{piece.color}{piece.letter}"
        return self.piece_images.get(key)

    def _init_board(self):
        """Инициализирует или сбрасывает игровую доску и переменные."""
        self.board = Board()
        self.turn = 'w'
        self.selected = None
        self.game_over = False
        self.game_over_text = ""
        self.promotion_pending = None
        self.history_states = []
        self.animation = None
        self.last_move = None
        self.time_limit = None
        self.time_w = 0
        self.time_b = 0
        self.last_tick = pg.time.get_ticks()
        self._update_window_caption()

    def _setup_menu(self):
        """Создает кнопки выбора времени."""
        self.time_buttons = []
        options = [5, 10, 15, 30, None]
        start_y = 200
        for i, mins in enumerate(options):
            rect = pg.Rect(WINDOW_WIDTH // 2 - 100, start_y + i * 70, 200, 50)
            text = f"{mins} минут" if mins else "Без времени"
            self.time_buttons.append({'rect': rect, 'time': mins, 'text': text})

    def _start_game(self, minutes):
        """Запускает игру с выбранным контролем времени."""
        self._init_board()
        if minutes is not None:
            self.time_limit = minutes * 60
            self.time_w = self.time_limit
            self.time_b = self.time_limit
        else:
            self.time_limit = None
            self.time_w = 0
            self.time_b = 0
        self.state = "playing"
        self.last_tick = pg.time.get_ticks()

    def _update_window_caption(self):
        """Обновляет заголовок окна в зависимости от состояния игры."""
        if self.state == "menu":
            pg.display.set_caption("Шахматы — Выбор времени")
        elif self.game_over:
            pg.display.set_caption(f"Шахматы — {self.game_over_text}")
        else:
            turn_text = "Белые" if self.turn == 'w' else "Чёрные"
            pg.display.set_caption(f"Шахматы — Ход: {turn_text}")

    def run(self):
        """Запускает главный игровой цикл."""
        while self.running:
            self.handle_events()
            if self.state == "playing":
                self.update_timer()
                self.update_animation()
            self.draw()
        pg.quit()

    def update_animation(self):
        """Завершает анимацию хода, когда время вышло."""
        if self.animation is None:
            return

        now = pg.time.get_ticks()
        if now - self.animation['start'] >= ANIM_DURATION_MS:
            anim = self.animation
            self.animation = None

            self.last_move = (
                anim['from_row'], anim['from_col'],
                anim['target_row'], anim['target_col']
            )

            self.board.move(
                anim['from_row'], anim['from_col'],
                anim['target_row'], anim['target_col']
            )

            if self.board.is_promotion(anim['target_row'], anim['target_col']):
                self.promotion_pending = (anim['target_row'], anim['target_col'])
            else:
                self.turn = 'b' if self.turn == 'w' else 'w'
                self._update_game_state()

    def update_timer(self):
        """Обновляет шахматные часы."""
        if self.time_limit is None or self.game_over or self.promotion_pending is not None or self.animation is not None:
            self.last_tick = pg.time.get_ticks()
            return

        current_ticks = pg.time.get_ticks()
        elapsed = (current_ticks - self.last_tick) / 1000.0

        if elapsed >= 1.0:
            seconds = int(elapsed)
            if self.turn == 'w':
                self.time_w -= seconds
                if self.time_w <= 0:
                    self.time_w = 0
                    self.game_over = True
                    self.game_over_text = "Время вышло! Победили Чёрные"
            else:
                self.time_b -= seconds
                if self.time_b <= 0:
                    self.time_b = 0
                    self.game_over = True
                    self.game_over_text = "Время вышло! Победили Белые"

            self.last_tick += seconds * 1000
            self._update_window_caption()

    def handle_events(self):
        """Ловит клики мыши, нажатия клавиш и закрытие окна."""
        for event in pg.event.get():
            if event.type == pg.QUIT:
                self.running = False

            elif event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                if self.state == "menu":
                    for btn in self.time_buttons:
                        if btn['rect'].collidepoint(event.pos):
                            self._start_game(btn['time'])
                            break
                elif self.state == "playing":
                    if self.menu_button_rect and self.menu_button_rect.collidepoint(event.pos):
                        self.state = "menu"
                        self._update_window_caption()
                        continue
                    if self.animation is not None:
                        continue
                    if self.promotion_pending is not None:
                        self._handle_promotion_click(*event.pos)
                    elif not self.game_over:
                        self.on_click(*event.pos)

            elif event.type == pg.KEYDOWN:
                if event.key == pg.K_u and self.state == "playing" and self.animation is None:
                    self.undo_move()

    def undo_move(self):
        """Отменяет последний ход."""
        if not self.history_states or self.game_over:
            return

        self.board = self.history_states.pop()
        self.turn = 'b' if self.turn == 'w' else 'w'
        self.selected = None
        self.promotion_pending = None
        self.animation = None
        self.last_move = None
        self.game_over = False
        self.game_over_text = ""
        self._update_game_state()
        self._update_window_caption()

    def _handle_promotion_click(self, x, y):
        """Обрабатывает клик по меню выбора фигуры при превращении."""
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

        if self.selected == (clicked_row, clicked_col):
            self.selected = None
            return

        from_row, from_col = self.selected
        mover = self.board.get(from_row, from_col)

        if clicked is not None and clicked.color == self.turn:
            self.selected = (clicked_row, clicked_col)
            return

        if mover.can_move(self.board, clicked_row, clicked_col):
            if not self.board.would_leave_king_in_check(from_row, from_col, clicked_row, clicked_col):
                self.history_states.append(copy.deepcopy(self.board))
                self.animation = {
                    'from_row': from_row,
                    'from_col': from_col,
                    'target_row': clicked_row,
                    'target_col': clicked_col,
                    'piece': mover,
                    'start': pg.time.get_ticks(),
                }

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

        if self.state == "menu":
            self._draw_menu()
        else:
            self._draw_game()

        pg.display.flip()

    def _draw_menu(self):
        """Рисует экран выбора времени партии."""
        title = self.title_font.render("Выберите время партии", True, (255, 255, 255))
        self.screen.blit(title, title.get_rect(center=(WINDOW_WIDTH // 2, 100)))

        mouse_pos = pg.mouse.get_pos()

        for btn in self.time_buttons:
            rect = btn['rect']
            is_hovered = rect.collidepoint(mouse_pos)
            color = (100, 150, 200) if is_hovered else (70, 100, 140)
            pg.draw.rect(self.screen, color, rect)
            pg.draw.rect(self.screen, (255, 255, 255), rect, 2)
            text = self.text_font.render(btn['text'], True, (255, 255, 255))
            self.screen.blit(text, text.get_rect(center=rect.center))

    def _draw_game(self):
        """Рисует игровую доску и элементы интерфейса."""
        self._draw_board()

        if self.selected is not None:
            self._draw_hints()

        self._draw_pieces()
        self._draw_sidebar()

        if self.animation is not None:
            self._draw_animated_piece()

        if self.promotion_pending is not None:
            self._draw_promotion_menu()

    def _draw_animated_piece(self):
        """Рисует фигуру в промежуточной точке во время анимации."""
        anim = self.animation
        now = pg.time.get_ticks()
        t = min(1.0, (now - anim['start']) / ANIM_DURATION_MS)
        t = 1 - (1 - t) ** 3

        start_x = anim['from_col'] * CELL_SIZE + CELL_SIZE // 2
        start_y = anim['from_row'] * CELL_SIZE + CELL_SIZE // 2
        end_x = anim['target_col'] * CELL_SIZE + CELL_SIZE // 2
        end_y = anim['target_row'] * CELL_SIZE + CELL_SIZE // 2

        cx = start_x + (end_x - start_x) * t
        cy = start_y + (end_y - start_y) * t

        piece = anim['piece']
        img = self._get_piece_image(piece)
        if img is not None:
            rect = img.get_rect(center=(cx, cy))
            self.screen.blit(img, rect)
        else:
            radius = CELL_SIZE // 2 - 6
            fill_color = (250, 250, 250) if piece.color == 'w' else (25, 25, 25)
            text_color = (0, 0, 0) if piece.color == 'w' else (255, 255, 255)
            pg.draw.circle(self.screen, fill_color, (cx, cy), radius)
            pg.draw.circle(self.screen, PIECE_BORDER, (cx, cy), radius, 4)
            label = self.piece_font.render(piece.letter, True, text_color)
            self.screen.blit(label, label.get_rect(center=(cx, cy)))

    def _draw_promotion_menu(self):
        """Рисует меню выбора фигуры при превращении пешки."""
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
        """Рисует клетки доски, подсветку последнего хода, шаха и выделения."""
        for row in range(8):
            for col in range(8):
                square_color = LIGHT if (row + col) % 2 == 0 else DARK
                pg.draw.rect(self.screen, square_color,
                             (col * CELL_SIZE, row * CELL_SIZE, CELL_SIZE, CELL_SIZE))

        if self.last_move is not None:
            from_row, from_col, target_row, target_col = self.last_move
            highlight = pg.Surface((CELL_SIZE, CELL_SIZE), pg.SRCALPHA)
            highlight.fill((255, 255, 0, 80))
            self.screen.blit(highlight, (from_col * CELL_SIZE, from_row * CELL_SIZE))
            self.screen.blit(highlight, (target_col * CELL_SIZE, target_row * CELL_SIZE))

        if self.board.is_in_check(self.turn):
            king_pos = self.board.find_king(self.turn)
            if king_pos is not None:
                krow, kcol = king_pos
                pg.draw.rect(self.screen, (255, 60, 60),
                             (kcol * CELL_SIZE, krow * CELL_SIZE, CELL_SIZE, CELL_SIZE), 5)

        if self.selected is not None:
            row, col = self.selected
            pg.draw.rect(self.screen, SELECT,
                         (col * CELL_SIZE, row * CELL_SIZE, CELL_SIZE, CELL_SIZE), 4)

    def _draw_hints(self):
        """Рисует подсказки возможных ходов для выбранной фигуры."""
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
        """Рисует все фигуры на их координатах."""
        anim_piece = self.animation['piece'] if self.animation else None

        for row in range(8):
            for col in range(8):
                piece = self.board.get(row, col)
                if piece is None:
                    continue
                if piece is anim_piece:
                    continue

                center_x = col * CELL_SIZE + CELL_SIZE // 2
                center_y = row * CELL_SIZE + CELL_SIZE // 2

                img = self._get_piece_image(piece)
                if img is not None:
                    rect = img.get_rect(center=(center_x, center_y))
                    self.screen.blit(img, rect)
                else:
                    radius = CELL_SIZE // 2 - 6
                    fill_color = (250, 250, 250) if piece.color == 'w' else (25, 25, 25)
                    text_color = (0, 0, 0) if piece.color == 'w' else (255, 255, 255)
                    pg.draw.circle(self.screen, fill_color, (center_x, center_y), radius)
                    pg.draw.circle(self.screen, PIECE_BORDER, (center_x, center_y), radius, 4)
                    label = self.piece_font.render(piece.letter, True, text_color)
                    self.screen.blit(label, label.get_rect(center=(center_x, center_y)))

    def _draw_sidebar(self):
        """Рисует панель справа с таймерами, подсказками и кнопкой меню."""
        x = BOARD_SIZE + 20
        turn_text = "Белые" if self.turn == 'w' else "Чёрные"

        if self.time_limit is not None:
            w_color = TIMER_WARNING if self.time_w < 60 else TIMER_COLOR
            b_color = TIMER_WARNING if self.time_b < 60 else TIMER_COLOR

            w_min, w_sec = divmod(self.time_w, 60)
            b_min, b_sec = divmod(self.time_b, 60)

            self.screen.blit(self.text_font.render(f"Белые: {w_min:02d}:{w_sec:02d}", True, w_color), (x, 20))
            self.screen.blit(self.text_font.render(f"Чёрные: {b_min:02d}:{b_sec:02d}", True, b_color), (x, 50))
        else:
            self.screen.blit(self.text_font.render("Без времени", True, TIMER_COLOR), (x, 20))

        self.screen.blit(
            self.text_font.render(f"Ход: {turn_text}", True, (255, 255, 255)),
            (x, 90)
        )

        if self.game_over_text:
            color = (255, 100, 100) if "Мат" in self.game_over_text or "Время" in self.game_over_text else (255, 200, 100)
            self.screen.blit(self.text_font.render(self.game_over_text, True, color), (x, 120))

        hints = [
            "U — отменить ход",
            "",
            "P — пешка", "R — ладья", "N — конь",
            "B — слон", "Q — ферзь", "K — король",
        ]

        start_y = 180
        for i, line in enumerate(hints):
            surf = self.history_font.render(line, True, (200, 200, 200))
            self.screen.blit(surf, (x, start_y + i * 24))

        self.menu_button_rect = pg.Rect(x, WINDOW_HEIGHT - 60, SIDEBAR_WIDTH - 40, 40)
        mouse_pos = pg.mouse.get_pos()
        hovered = self.menu_button_rect.collidepoint(mouse_pos)
        btn_color = (100, 150, 200) if hovered else (70, 100, 140)
        pg.draw.rect(self.screen, btn_color, self.menu_button_rect)
        pg.draw.rect(self.screen, (255, 255, 255), self.menu_button_rect, 2)
        btn_text = self.text_font.render("В меню", True, (255, 255, 255))
        self.screen.blit(btn_text, btn_text.get_rect(center=self.menu_button_rect.center))