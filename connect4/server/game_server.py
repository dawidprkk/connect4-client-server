from typing import Optional

from connect4.server.bot_player import BotPlayer, BasicBotStrategy
from connect4.server.exceptions import IncorrectGameStateException
from connect4.server.game_session import GameSession
from connect4.server.models import GameStatus, MoveResponse, MoveRequest, PlayerInfo
from connect4.server.move_evaluator import MoveEvaluator


class GameServer:
    def __init__(self):
        self.game_session: Optional[GameSession] = None
        self.move_evaluator = MoveEvaluator()


    def create_game(self) -> GameStatus:
        if self.game_session is not None:
            raise IncorrectGameStateException("Game session already exists")

        basic_bot_strategy = BasicBotStrategy(self.move_evaluator)
        bot_player = BotPlayer(basic_bot_strategy)

        self.game_session = GameSession(self.move_evaluator, bot_player)
        self.game_session.add_player("Bot Player", is_bot=True)

        return self.game_session.get_status()

    def add_player(self, player_name: str, is_bot: bool = False) -> PlayerInfo:
        if self.game_session is None:
            raise IncorrectGameStateException("No game session exists")
        
        return self.game_session.add_player(player_name, is_bot)

    def make_move(self, move_request: MoveRequest) -> MoveResponse:
        if self.game_session is None:
            raise IncorrectGameStateException("No game session exists")
        
        return self.game_session.make_move(move_request)

    def get_game_status(self) -> GameStatus:
        if self.game_session is None:
            raise IncorrectGameStateException("No game session exists")
        
        return self.game_session.get_status()

    def reset_game(self) -> None:
        if self.game_session is None:
            raise IncorrectGameStateException("No game session exists")
        
        self.game_session.reset_board()

    def get_bot_move(self) -> int:
        if self.game_session is None:
            raise IncorrectGameStateException("No game session exists")
        
        return self.game_session.get_bot_move()
