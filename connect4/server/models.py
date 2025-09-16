from dataclasses import dataclass
from enum import Enum
from typing import Optional, List, Dict, Union

class GameState(Enum):
    WAITING_FOR_PLAYERS = "waiting_for_players"
    IN_PROGRESS = "in_progress"
    FINISHED = "finished"

class Checker(Enum):
    YELLOW = "Y"
    RED = "R"

@dataclass
class Position:
    row: int
    column: int

@dataclass
class PlayerInfo:
    id: str
    name: str
    checker: Checker
    is_bot: bool = False
    score: float = 0.0


@dataclass
class GameStatus:
    state: GameState
    current_player_id: Optional[str]
    board_state: List[List[Checker]]
    players: List[PlayerInfo]
    winner: Optional[PlayerInfo] = None
    is_draw: bool = False
    
    @property
    def scores(self) -> Dict[str, float]:
        return {player.id: player.score for player in self.players}
    
    @property
    def winner_id(self) -> Optional[str]:
        return self.winner.id if self.winner else None


@dataclass
class MoveRequest:
    player_id: str
    column: int


@dataclass
class MoveSuccessResponse:
    game_status: GameStatus
    success: bool = True


@dataclass
class MoveFailureResponse:
    error_message: str
    success: bool = False


MoveResponse = Union[MoveSuccessResponse, MoveFailureResponse]
