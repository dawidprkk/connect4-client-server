from abc import ABC, abstractmethod
from typing import List
from connect4.server.models import Checker
from connect4.server.game_server import GameStatus


class UIInterface(ABC):
    @abstractmethod
    def display_board(self, board_state: List[List[Checker]]) -> None:
        pass
    
    @abstractmethod
    def display_game_status(self, status: GameStatus) -> None:
        pass
    
    @abstractmethod
    def announce_winner(self, winner_name: str) -> None:
        pass
    
    @abstractmethod
    def announce_draw(self) -> None:
        pass
    
    @abstractmethod
    def announce_current_turn(self, player_name: str, checker_name: str) -> None:
        pass
    
    @abstractmethod
    def announce_assigned_checker(self, checker: Checker):
        pass
    
    @abstractmethod
    def get_player_name(self) -> str:
        pass
    
    @abstractmethod
    def get_player_move(self, player_name: str, checker_name: str, max_column: int) -> int:
        pass
    
    @abstractmethod
    def ask_continue_game(self) -> bool:
        pass
    
    @abstractmethod
    def display_error(self, error_message: str) -> None:
        pass
    
    @abstractmethod
    def display_bot_move(self, bot_name: str, column: int, checker_name: str) -> None:
        pass
    
    @abstractmethod
    def display_welcome(self) -> None:
        pass
    
    @abstractmethod
    def display_goodbye(self) -> None:
        pass
