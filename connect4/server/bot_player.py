import random
from abc import ABC, abstractmethod
from typing import List

from connect4.server.models import Checker
from connect4.server.game_board import GameBoard, Position
from connect4.server.move_evaluator import MoveEvaluator


class BotStrategy(ABC):

    def __init__(self, move_evaluator: MoveEvaluator):
        self.move_evaluator = move_evaluator

    @abstractmethod
    def get_move(self, board: GameBoard, checker: Checker) -> int:
        pass


class BasicBotStrategy(BotStrategy):

    def get_move(self, board: GameBoard, checker: Checker) -> int:
        cols = board.columns

        valid_moves = self._get_all_valid_moves(board)
        
        for move in valid_moves:
            if self._would_win(board, move, checker, self.move_evaluator):
                return move
        
        opponent_checker = self._get_opponent_checker(checker)
        for move in valid_moves:
            if self._would_win(board, move, opponent_checker, self.move_evaluator):
                return move
        
        center = cols // 2
        candidates = [center] + [center - 1, center + 1] + [center - 2, center + 2]
        for col in candidates:
            if col in valid_moves:
                return col

        if valid_moves:
            return random.choice(valid_moves)
        
        raise RuntimeError("No valid moves available for the bot")
    
    def _get_all_valid_moves(self, board: GameBoard) -> List[int]:
        valid_moves = []
        board_state = board.get_board_state()
        for col in range(board.columns):
            if board_state[0][col] is None:
                valid_moves.append(col)

        return valid_moves
    
    def _would_win(self, board: GameBoard, col: int, checker: Checker, move_evaluator: MoveEvaluator) -> bool:
        state = board.get_board_state()
        rows = len(state)
        
        chosen_row = None
        for row in reversed(range(rows)):
            if state[row][col] is None:
                chosen_row = row
                break
        
        if chosen_row is None:
            return False
        
        state[chosen_row][col] = checker
        result = move_evaluator.check_result(state, Position(chosen_row, col), checker)
        
        return result.winning_checker == checker
    
    def _get_opponent_checker(self, checker: Checker) -> Checker:
        return Checker.YELLOW if checker == Checker.RED else Checker.RED


class BotPlayer:

    def  __init__(self, strategy: BotStrategy):
        self.strategy = strategy
    
    def get_move(self, board: GameBoard, checker: Checker) -> int:
        return self.strategy.get_move(board, checker)
