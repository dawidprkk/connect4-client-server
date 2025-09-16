import pytest

from connect4.server.move_evaluator import MoveEvaluator, MoveResult
from connect4.server.models import Checker, Position


@pytest.fixture
def move_evaluator():
    return MoveEvaluator()


@pytest.fixture
def empty_board():
    return [[None for _ in range(7)] for _ in range(6)]


@pytest.fixture
def board_with_horizontal_win():
    board = [[None for _ in range(7)] for _ in range(6)]
    # Place 4 RED checkers horizontally in bottom row
    for col in range(4):
        board[5][col] = Checker.RED
    return board


@pytest.fixture
def board_with_vertical_win():
    board = [[None for _ in range(7)] for _ in range(6)]
    # Place 4 RED checkers vertically in column 3
    for row in range(2, 6):
        board[row][3] = Checker.RED
    return board


@pytest.fixture
def board_with_anti_diagonal_win():
    board = [[None for _ in range(7)] for _ in range(6)]
    # Place 4 RED checkers diagonally
    positions = [(5, 0), (4, 1), (3, 2), (2, 3)]
    for row, col in positions:
        board[row][col] = Checker.RED
    return board

@pytest.fixture
def board_with_main_diagonal_win():
    board = [[None for _ in range(7)] for _ in range(6)]
    # Place 4 RED checkers diagonally
    positions = [(2, 0), (3, 1), (4, 2), (5, 3)]
    for row, col in positions:
        board[row][col] = Checker.RED
    return board


@pytest.fixture
def board_with_draw():
    board = [[None for _ in range(7)] for _ in range(6)]
    # Fill top row alternating colors
    for col in range(7):
        board[0][col] = Checker.RED if col % 2 == 0 else Checker.YELLOW
    return board



def test_check_result_normal_move(move_evaluator, empty_board):
    position = Position(5, 3)
    result = move_evaluator.check_result(empty_board, position, Checker.RED)
    
    assert isinstance(result, MoveResult)
    assert result.is_draw is False
    assert result.winning_checker is None


def test_check_result_horizontal_win(move_evaluator, board_with_horizontal_win):
    position = Position(5, 3)
    result = move_evaluator.check_result(board_with_horizontal_win, position, Checker.RED)
    
    assert result.is_draw is False
    assert result.winning_checker == Checker.RED


def test_check_result_vertical_win(move_evaluator, board_with_vertical_win):
    position = Position(2, 3)  # Top of the vertical line
    result = move_evaluator.check_result(board_with_vertical_win, position, Checker.RED)
    
    assert result.is_draw is False
    assert result.winning_checker == Checker.RED


def test_check_result_diagonal_win(move_evaluator, board_with_anti_diagonal_win):
    position = Position(2, 3)  # Top of the diagonal line
    result = move_evaluator.check_result(board_with_anti_diagonal_win, position, Checker.RED)
    
    assert result.is_draw is False
    assert result.winning_checker == Checker.RED


def test_check_result_main_diagonal_win(move_evaluator, board_with_main_diagonal_win):
    position = Position(5, 3)  # Bottom of the diagonal line
    result = move_evaluator.check_result(board_with_main_diagonal_win, position, Checker.RED)

    assert result.is_draw is False
    assert result.winning_checker == Checker.RED


def test_check_result_draw(move_evaluator, board_with_draw):
    position = Position(0, 0)  # Any position in the full top row
    result = move_evaluator.check_result(board_with_draw, position, Checker.RED)
    
    assert result.is_draw is True
    assert result.winning_checker is None


def test_complex_board_scenario(move_evaluator):
    board = [[None for _ in range(7)] for _ in range(6)]
    
    # Create a complex scenario
    board[5][0] = Checker.RED
    board[5][1] = Checker.YELLOW
    board[5][2] = Checker.RED
    board[5][3] = Checker.YELLOW
    board[4][0] = Checker.YELLOW
    board[4][1] = Checker.RED
    board[4][2] = Checker.YELLOW
    board[3][0] = Checker.RED
    board[3][1] = Checker.YELLOW
    board[2][0] = Checker.YELLOW
    
    position = Position(2, 0)
    result = move_evaluator.check_result(board, position, Checker.YELLOW)
    
    # Should detect vertical win for YELLOW
    assert result.winning_checker == Checker.YELLOW
    assert result.is_draw is False
