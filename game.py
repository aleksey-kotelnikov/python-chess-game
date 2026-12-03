import pygame as pg
from constants import *
from board import Board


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
        self._update_window_caption()

    def _update_window_caption(self):
        """Обновляет заголовок окна в зависимости от хода."""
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
        pass

    def on_click(self, x, y):
        """Обрабатывает клики по доске."""
        pass

    def draw(self):
        """Отрисовывает всё окно."""
        pass
        
    def _draw_board(self):
        """Рисует клетки и выделение выбранной фигуры."""
        pass

    def _draw_pieces(self):
        """Рисует все фигуры на их координатах."""
        pass

    def _draw_sidebar(self):
        """Рисует панель справа с подсказками."""
        pass