import pytest
from board import Board
from all_pieces import Pawn, Rook, Knight, Bishop, Queen, King


def make_board():
    """Возвращает новую доску в начальной позиции."""
    return Board()


def empty_board():
    """Возвращает пустую доску для изолированных тестов."""
    b = Board()
    b.grid = [[None] * 8 for _ in range(8)]
    b.en_passant_target = None
    return b


class TestPawn:
    def test_pawn_single_step(self):
        b = make_board()
        pawn = b.get(6, 4)
        assert pawn.can_move(b, 5, 4)

    def test_pawn_double_step_from_start(self):
        b = make_board()
        pawn = b.get(6, 4)
        assert pawn.can_move(b, 4, 4)

    def test_pawn_cannot_double_step_after_move(self):
        b = empty_board()
        p = Pawn('w', 5, 4)
        b.grid[5][4] = p
        assert not p.can_move(b, 3, 4)

    def test_pawn_cannot_move_backward(self):
        b = make_board()
        pawn = b.get(6, 4)
        assert not pawn.can_move(b, 7, 4)

    def test_pawn_captures_diagonally(self):
        b = empty_board()
        p = Pawn('w', 4, 4)
        enemy = Pawn('b', 3, 3)
        b.grid[4][4] = p
        b.grid[3][3] = enemy
        assert p.can_move(b, 3, 3)

    def test_pawn_cannot_capture_forward(self):
        b = empty_board()
        p = Pawn('w', 4, 4)
        enemy = Pawn('b', 3, 4)
        b.grid[4][4] = p
        b.grid[3][4] = enemy
        assert not p.can_move(b, 3, 4)


class TestKnight:
    def test_knight_valid_L_move(self):
        b = empty_board()
        n = Knight('w', 4, 4)
        b.grid[4][4] = n
        assert n.can_move(b, 2, 3)
        assert n.can_move(b, 6, 5)
        assert n.can_move(b, 3, 6)

    def test_knight_invalid_move(self):
        b = empty_board()
        n = Knight('w', 4, 4)
        b.grid[4][4] = n
        assert not n.can_move(b, 4, 5)
        assert not n.can_move(b, 5, 5)


class TestRook:
    def test_rook_moves_horizontally(self):
        b = empty_board()
        r = Rook('w', 4, 4)
        b.grid[4][4] = r
        assert r.can_move(b, 4, 7)

    def test_rook_cannot_jump_over_piece(self):
        b = empty_board()
        r = Rook('w', 4, 0)
        blocker = Pawn('w', 4, 3)
        b.grid[4][0] = r
        b.grid[4][3] = blocker
        assert not r.can_move(b, 4, 7)


class TestKing:
    def test_king_moves_one_square(self):
        b = empty_board()
        k = King('w', 4, 4)
        b.grid[4][4] = k
        assert k.can_move(b, 4, 5)
        assert k.can_move(b, 5, 5)

    def test_king_cannot_move_two_squares(self):
        b = empty_board()
        k = King('w', 4, 4)
        b.grid[4][4] = k
        assert not k.can_move(b, 4, 6)


class TestCheckDetection:
    def test_king_in_check_by_rook(self):
        b = empty_board()
        wking = King('w', 4, 4)
        brook = Rook('b', 4, 0)
        b.grid[4][4] = wking
        b.grid[4][0] = brook
        assert b.is_in_check('w')

    def test_king_not_in_check_initially(self):
        b = make_board()
        assert not b.is_in_check('w')