import copy
from typing import List, Optional

from connect4.server.exceptions import ColumnOutOfRangeError, ColumnFullError
from connect4.server.models import Checker
from connect4.server.models import Position
from connect4.server.move_evaluator import MoveEvaluator, MoveResult


class GameBoard:
    def __init__(self, move_evaluator: MoveEvaluator, rows: int = 6, columns: int = 7):
        self.rows = rows
        self.columns = columns
        self.grid: List[List[Optional[Checker]]] = [[None for _ in range(columns)] for _ in range(rows)]
        self.move_evaluator = move_evaluator

    def add_checker(self, column: int, checker: Checker) -> MoveResult:
        self._validate_move(column)
        for row in reversed(range(self.rows)):
            if self.grid[row][column] is None:
                self.grid[row][column] = checker
                new_checker_position = Position(row, column)
                return self.move_evaluator.check_result(self.grid, new_checker_position, checker)
        
        raise RuntimeError(f"Unexpected board state: column {column} passed validation but has no empty slots.")

    def get_board_state(self) -> List[List[Checker]]:
        return copy.deepcopy(self.grid)

    def _validate_move(self, column: int) -> None:
        if self._is_column_out_of_range(column):
            raise ColumnOutOfRangeError(column, self.columns - 1)
        if self._is_column_full(column):
            raise ColumnFullError(column)

    def _is_column_full(self, column: int) -> bool:
        return self.grid[0][column] is not None

    def _is_column_out_of_range(self, column: int) -> bool:
        return column < 0 or column >= self.columns


