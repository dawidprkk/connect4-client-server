import pytest
from unittest.mock import Mock

from connect4.server.game_board import GameBoard
from connect4.server.exceptions import ColumnOutOfRangeError, ColumnFullError
from connect4.server.models import Checker, Position
from connect4.server.move_evaluator import MoveEvaluator, MoveResult


@pytest.fixture
def move_evaluator():
    return Mock(spec=MoveEvaluator)


@pytest.fixture
def game_board(move_evaluator):
    return GameBoard(move_evaluator)


@pytest.fixture
def custom_board(move_evaluator):
    return GameBoard(move_evaluator, rows=4, columns=5)



def test_add_checker_success(game_board, move_evaluator):
    move_result = MoveResult(is_draw=False, winning_checker=None)
    move_evaluator.check_result.return_value = move_result
    
    result = game_board.add_checker(3, Checker.RED)
    
    assert result == move_result
    assert game_board.grid[5][3] == Checker.RED  # Bottom row
    move_evaluator.check_result.assert_called_once_with(
        game_board.grid, Position(5, 3), Checker.RED
    )


def test_add_checker_stacking(game_board, move_evaluator):
    move_result = MoveResult(is_draw=False, winning_checker=None)
    move_evaluator.check_result.return_value = move_result
    
    # Add first checker
    game_board.add_checker(3, Checker.RED)
    assert game_board.grid[5][3] == Checker.RED
    
    # Add second checker in same column
    game_board.add_checker(3, Checker.YELLOW)
    assert game_board.grid[4][3] == Checker.YELLOW
    assert game_board.grid[5][3] == Checker.RED  # First checker still there


def test_add_checker_column_out_of_range_negative(game_board):
    with pytest.raises(ColumnOutOfRangeError) as exc_info:
        game_board.add_checker(-1, Checker.RED)
    
    assert "Column -1 is out of range" in str(exc_info.value)


def test_add_checker_column_out_of_range_too_high(game_board):
    with pytest.raises(ColumnOutOfRangeError) as exc_info:
        game_board.add_checker(7, Checker.RED)
    
    assert "Column 7 is out of range" in str(exc_info.value)


def test_add_checker_column_full(game_board, move_evaluator):
    move_result = MoveResult(is_draw=False, winning_checker=None)
    move_evaluator.check_result.return_value = move_result
    
    # Fill column 3 completely
    for _ in range(6):
        game_board.add_checker(3, Checker.RED)
    
    # Try to add one more checker
    with pytest.raises(ColumnFullError) as exc_info:
        game_board.add_checker(3, Checker.YELLOW)
    
    assert "Column 3 is full" in str(exc_info.value)


def test_get_board_state_empty_board(game_board):
    board_state = game_board.get_board_state()
    
    assert len(board_state) == 6
    assert len(board_state[0]) == 7
    assert all(cell is None for row in board_state for cell in row)
    
    # Ensure it's immutable
    board_state[0][0] = Checker.RED
    assert game_board.grid[0][0] is None


def test_get_board_state_with_checkers(game_board, move_evaluator):
    move_result = MoveResult(is_draw=False, winning_checker=None)
    move_evaluator.check_result.return_value = move_result
    
    game_board.add_checker(0, Checker.RED)
    game_board.add_checker(3, Checker.YELLOW)
    
    board_state = game_board.get_board_state()
    
    assert board_state[5][0] == Checker.RED
    assert board_state[5][3] == Checker.YELLOW

