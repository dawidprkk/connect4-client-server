import pytest
from unittest.mock import Mock, patch

from connect4.server.game_session import GameSession
from connect4.server.exceptions import IncorrectGameStateException
from connect4.server.models import (
    GameStatus, GameState, MoveRequest, MoveResponse, PlayerInfo, Checker,
    MoveSuccessResponse, MoveFailureResponse
)
from connect4.server.move_evaluator import MoveEvaluator, MoveResult
from connect4.server.bot_player import BotPlayer



def test_add_player_first_player():
    game_session = GameSession(MoveEvaluator(), Mock(spec=BotPlayer))
    player = game_session.add_player("Player 1", is_bot=False)
    
    assert isinstance(player, PlayerInfo)
    assert player.name == "Player 1"
    assert player.is_bot is False
    assert player.checker == Checker.RED
    assert player.id == "player_1"
    assert player.score == 0.0
    assert len(game_session.players) == 1
    assert game_session.state == GameState.WAITING_FOR_PLAYERS


def test_add_player_second_player():
    game_session = GameSession(MoveEvaluator(), Mock(spec=BotPlayer))
    game_session.add_player("Player 1", is_bot=False)
    player2 = game_session.add_player("Player 2", is_bot=True)
    
    assert isinstance(player2, PlayerInfo)
    assert player2.name == "Player 2"
    assert player2.is_bot is True
    assert player2.checker == Checker.YELLOW
    assert player2.id == "player_2"
    assert len(game_session.players) == 2
    assert game_session.state == GameState.IN_PROGRESS


def test_add_player_too_many_players():
    game_session = GameSession(MoveEvaluator(), Mock(spec=BotPlayer))
    game_session.add_player("Player 1")
    game_session.add_player("Player 2")
    
    with pytest.raises(IncorrectGameStateException) as exc_info:
        game_session.add_player("Player 3")
    
    assert "Game already has maximum number of players" in str(exc_info.value)


def test_make_move_game_not_in_progress():
    game_session = GameSession(MoveEvaluator(), Mock(spec=BotPlayer))
    move_request = MoveRequest(player_id="player_1", column=3)
    response = game_session.make_move(move_request)
    
    assert isinstance(response, MoveFailureResponse)
    assert response.success is False
    assert "Game is not in progress" in response.error_message


def test_make_move_wrong_player_turn():
    game_session = GameSession(MoveEvaluator(), Mock(spec=BotPlayer))
    game_session.add_player("Player 1")
    game_session.add_player("Player 2")
    
    wrong_player_id = "wrong_player"
    move_request = MoveRequest(player_id=wrong_player_id, column=3)
    response = game_session.make_move(move_request)
    
    assert isinstance(response, MoveFailureResponse)
    assert response.success is False
    assert "It's not your turn" in response.error_message


@patch('connect4.server.game_session.random.shuffle')
def test_make_move_success(mock_shuffle):
    # Don't shuffle players for predictable testing
    mock_shuffle.return_value = None
    
    game_session = GameSession(MoveEvaluator(), Mock(spec=BotPlayer))
    player1 = game_session.add_player("Player 1")
    game_session.add_player("Player 2")

    # Mock the board to return a successful move result
    with patch.object(game_session.board, 'add_checker') as mock_add_checker:
        mock_add_checker.return_value = MoveResult(is_draw=False, winning_checker=None)
        
        move_request = MoveRequest(player_id=player1.id, column=3)
        response = game_session.make_move(move_request)
        
        assert isinstance(response, MoveSuccessResponse)
        assert response.success is True
        assert isinstance(response.game_status, GameStatus)


def test_make_move_exception_handling():
    game_session = GameSession(MoveEvaluator(), Mock(spec=BotPlayer))
    game_session.add_player("Player 1")
    game_session.add_player("Player 2")
    
    # Mock the board to raise an exception
    with patch.object(game_session.board, 'add_checker') as mock_add_checker:
        mock_add_checker.side_effect = Exception("Test exception")
        
        current_player = game_session.players[game_session.current_player_index]
        move_request = MoveRequest(player_id=current_player.id, column=3)
        response = game_session.make_move(move_request)
        
        assert isinstance(response, MoveFailureResponse)
        assert response.success is False
        assert "Test exception" in response.error_message


def test_get_bot_move_success():
    bot_player = Mock(spec=BotPlayer)
    game_session = GameSession(MoveEvaluator(), bot_player)
    game_session.add_player("Bot Player", is_bot=True)
    game_session.add_player("Human Player", is_bot=False)
    
    # Set current player to bot
    game_session.current_player_index = 0
    if not game_session.players[0].is_bot:
        game_session.current_player_index = 1
    
    bot_player.get_move.return_value = 3
    
    move = game_session.get_bot_move()
    assert move == 3
    bot_player.get_move.assert_called_once()


def test_get_bot_move_no_players():
    game_session = GameSession(MoveEvaluator(), Mock(spec=BotPlayer))
    with pytest.raises(IncorrectGameStateException) as exc_info:
        game_session.get_bot_move()
    
    assert "Game has no players" in str(exc_info.value)


def test_get_bot_move_current_player_not_bot():
    game_session = GameSession(MoveEvaluator(), Mock(spec=BotPlayer))
    game_session.add_player("Human Player", is_bot=False)
    game_session.add_player("Bot Player", is_bot=True)
    
    # Ensure current player is human
    game_session.current_player_index = 0
    if game_session.players[0].is_bot:
        game_session.current_player_index = 1
    
    with pytest.raises(IncorrectGameStateException) as exc_info:
        game_session.get_bot_move()
    
    assert "Current player is not a bot" in str(exc_info.value)


def test_reset_board():
    game_session = GameSession(MoveEvaluator(), Mock(spec=BotPlayer))
    game_session.add_player("Player 1")
    game_session.add_player("Player 2")
    
    # Set some game state
    game_session.state = GameState.FINISHED
    game_session.winner = game_session.players[0]
    game_session.is_draw = True
    
    game_session.reset_board()
    
    assert game_session.state == GameState.IN_PROGRESS
    assert game_session.winner is None
    assert game_session.is_draw is False
    assert game_session.current_player_index == 0


def test_get_status():
    game_session = GameSession(MoveEvaluator(), Mock(spec=BotPlayer))
    game_session.add_player("Player 1")
    game_session.add_player("Player 2")
    
    status = game_session.get_status()
    
    assert isinstance(status, GameStatus)
    assert status.state == GameState.IN_PROGRESS
    assert status.current_player_id is not None
    assert len(status.players) == 2
    assert status.winner is None
    assert status.is_draw is False
