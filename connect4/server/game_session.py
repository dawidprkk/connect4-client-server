import random
from typing import Optional, List

from connect4.server.exceptions import IncorrectGameStateException
from connect4.server.models import GameStatus, GameState, MoveResponse, MoveRequest, PlayerInfo, MoveFailureResponse, MoveSuccessResponse
from connect4.server.game_board import GameBoard
from connect4.server.bot_player import BotPlayer
from connect4.server.models import Checker
from connect4.server.move_evaluator import MoveResult, MoveEvaluator


class GameSession:
    def __init__(self, move_evaluator: MoveEvaluator, bot_player: Optional[BotPlayer] = None):
        self.board = GameBoard(move_evaluator)
        self.move_evaluator = move_evaluator
        self.bot_player = bot_player
        self.players: List[PlayerInfo] = []
        self.current_player_index: int = 0
        self.state = GameState.WAITING_FOR_PLAYERS
        self.winner: Optional[PlayerInfo] = None
        self.is_draw: bool = False

    def add_player(self, player_name: str, is_bot: bool = False) -> PlayerInfo:
        if len(self.players) >= 2:
            raise IncorrectGameStateException("Game already has maximum number of players")

        checker = Checker.RED if len(self.players) == 0 else Checker.YELLOW
        player_id = f"player_{len(self.players) + 1}"

        player = PlayerInfo(
            id=player_id,
            name=player_name,
            checker=checker,
            is_bot=is_bot,
            score=0.0
        )

        self.players.append(player)

        if len(self.players) == 2:
            random.shuffle(self.players)
            self.state = GameState.IN_PROGRESS

        return player

    def make_move(self, move_request: MoveRequest) -> MoveResponse:
        if self.state != GameState.IN_PROGRESS:
            return MoveFailureResponse(
                error_message="Game is not in progress",
            )

        if move_request.player_id != self.players[self.current_player_index].id:
            return MoveFailureResponse(
                error_message="It's not your turn",
            )

        current_player = self.players[self.current_player_index]

        try:
            move_result = self.board.add_checker(move_request.column, current_player.checker)

            self._update_game_results(move_result, current_player)

            if self.state == GameState.IN_PROGRESS:
                self._switch_to_next_player()

            return MoveSuccessResponse(
                game_status=self.get_status(),
            )
        except Exception as e:
            return MoveFailureResponse(
                error_message=str(e),
            )

    def get_bot_move(self) -> int:
        if not self.players:
            raise IncorrectGameStateException("Game has no players")

        current_player = self.players[self.current_player_index]
        if not current_player.is_bot:
            raise IncorrectGameStateException("Current player is not a bot")

        return self.bot_player.get_move(self.board, current_player.checker)

    def reset_board(self):
        self.board = GameBoard(self.move_evaluator)
        self.state = GameState.IN_PROGRESS
        self.winner = None
        self.is_draw = False

        if self.players:
            random.shuffle(self.players)
            self.current_player_index = 0


    def get_status(self) -> GameStatus:
        current_player_id = self._get_current_player_id()

        return GameStatus(
            state=self.state,
            current_player_id=current_player_id,
            board_state=self.board.get_board_state(),
            players=self.players.copy(),
            winner=self.winner,
            is_draw=self.is_draw
        )

    def _get_current_player_id(self) -> Optional[str]:
        if self.state == GameState.IN_PROGRESS and self.players:
            return self.players[self.current_player_index].id
        return None

    def _switch_to_next_player(self):
        self.current_player_index = (self.current_player_index + 1) % len(self.players)

    def _update_game_results(self, move_result: MoveResult, player: PlayerInfo):
        if move_result.winning_checker:
            self.state = GameState.FINISHED
            self.winner = player
            player.score += 1.0
        elif move_result.is_draw:
            self.state = GameState.FINISHED
            self.is_draw = True
            # award 0.5 points to all players for a draw
            for p in self.players:
                p.score += 0.5