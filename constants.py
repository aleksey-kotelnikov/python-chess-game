CELL_SIZE: int = 100
BOARD_SIZE: int = 8 * CELL_SIZE
SIDEBAR_WIDTH: int = 250
WINDOW_WIDTH: int = BOARD_SIZE + SIDEBAR_WIDTH
WINDOW_HEIGHT: int = BOARD_SIZE

LIGHT: tuple[int, int, int] = (255, 255, 255)
DARK: tuple[int, int, int] = (47, 79, 79)
SELECT: tuple[int, int, int] = (255, 0, 0)
PIECE_BORDER: tuple[int, int, int] = (255, 180, 0)

HINT_EMPTY: tuple[int, int, int] = (100, 200, 100)
HINT_CAPTURE: tuple[int, int, int] = (220, 80, 80)

TIME_LIMIT: int = 600
TIMER_COLOR: tuple[int, int, int] = (255, 255, 255)
TIMER_WARNING: tuple[int, int, int] = (255, 100, 100)

ANIM_DURATION_MS: int = 200

PIECE_IMAGES_PATH = "assets/pieces"