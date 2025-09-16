from dataclasses import dataclass
from typing import List, Optional

from connect4.server.models import Checker
from connect4.server.models import Position


@dataclass
class MoveResult:
    is_draw: bool = False
    winning_checker: Optional[Checker] = None

class MoveEvaluator:
    def check_result(self, board_state: List[List[Checker]], last_position: Position, checker: Checker) -> MoveResult:
        if self._check_victory(board_state, last_position, checker):
            return MoveResult(is_draw=False, winning_checker=checker)

        if self._check_draw(board_state):
            return MoveResult(is_draw=True, winning_checker=None)

        return MoveResult(is_draw=False, winning_checker=None)

    def _check_victory(self, board_state: List[List[Checker]], position: Position, checker):
        row, col = position.row, position.column
        return (self._check_direction(board_state, row, col, checker, 1, 0) or  # Vertical
                self._check_direction(board_state, row, col, checker, 0, 1) or  # Horizontal
                self._check_direction(board_state, row, col, checker, 1, 1) or  # Diagonal /
                self._check_direction(board_state, row, col, checker, 1, -1)) # Diagonal \

    def _check_direction(self, board_state, row, col, checker, delta_row, delta_col) -> bool:
        if board_state[row][col] != checker:
            return False
        count = 1
        count += self._count_in_direction(board_state, row, col, checker, delta_row, delta_col)
        count += self._count_in_direction(board_state, row, col, checker, -delta_row, -delta_col)
        return count >= 4

    def _count_in_direction(self, board_state, row, col, checker, delta_row, delta_col):
        count = 0
        r, c = row + delta_row, col + delta_col
        while 0 <= r < len(board_state) and 0 <= c < len(board_state[0]) and board_state[r][c] == checker:
            count += 1
            r += delta_row
            c += delta_col
        return count

    def _check_draw(self, board_state):
        first_row = board_state[0]
        return all(cell is not None for cell in first_row)
