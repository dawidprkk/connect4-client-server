import pytest
from unittest.mock import Mock, patch

from connect4.server.game_server import GameServer
from connect4.server.exceptions import IncorrectGameStateException
from connect4.server.models import GameStatus, GameState, MoveRequest, MoveSuccessResponse, MoveFailureResponse, PlayerInfo, Checker



def test_create_game_success():
    game_server = GameServer()
    game_status = game_server.create_game()
    
    assert game_server.game_session is not None
    assert isinstance(game_status, GameStatus)
    assert game_status.state == GameState.WAITING_FOR_PLAYERS
    assert len(game_status.players) == 1
    assert game_status.players[0].is_bot is True
    assert game_status.players[0].name == "Bot Player"


def test_create_game_when_session_exists():
    game_server = GameServer()
    game_server.create_game()
    
    with pytest.raises(IncorrectGameStateException) as exc_info:
        game_server.create_game()
    
    assert "Game session already exists" in str(exc_info.value)


def test_add_player_success():
    game_server = GameServer()
    game_server.create_game()
    
    player = game_server.add_player("Test Player", is_bot=False)
    
    assert isinstance(player, PlayerInfo)
    assert player.name == "Test Player"
    assert player.is_bot is False
    assert player.checker in [Checker.RED, Checker.YELLOW]


def test_add_player_no_session():
    game_server = GameServer()
    with pytest.raises(IncorrectGameStateException) as exc_info:
        game_server.add_player("Test Player")
    
    assert "No game session exists" in str(exc_info.value)


def test_make_move_success():
    game_server = GameServer()
    game_server.create_game()
    player = game_server.add_player("Test Player", is_bot=False)
    
    move_request = MoveRequest(player_id=player.id, column=3)
    response = game_server.make_move(move_request)
    
    assert isinstance(response, (MoveSuccessResponse, MoveFailureResponse))
    assert hasattr(response, 'success')


def test_make_move_no_session():
    game_server = GameServer()
    move_request = MoveRequest(player_id="test_player", column=3)
    
    with pytest.raises(IncorrectGameStateException) as exc_info:
        game_server.make_move(move_request)
    
    assert "No game session exists" in str(exc_info.value)


def test_get_game_status_success():
    game_server = GameServer()
    game_server.create_game()
    
    status = game_server.get_game_status()
    
    assert isinstance(status, GameStatus)
    assert status.state == GameState.WAITING_FOR_PLAYERS


def test_get_game_status_no_session():
    game_server = GameServer()
    with pytest.raises(IncorrectGameStateException) as exc_info:
        game_server.get_game_status()
    
    assert "No game session exists" in str(exc_info.value)


def test_reset_game_success():
    game_server = GameServer()
    game_server.create_game()
    game_server.add_player("Test Player")
    
    # Should not raise exception
    game_server.reset_game()


def test_reset_game_no_session():
    game_server = GameServer()
    with pytest.raises(IncorrectGameStateException) as exc_info:
        game_server.reset_game()
    
    assert "No game session exists" in str(exc_info.value)


def test_get_bot_move_success():
    game_server = GameServer()
    game_server.create_game()
    game_server.add_player("Human Player", is_bot=False)
    
    # Mock the game session to have bot as current player
    with patch.object(game_server.game_session, 'get_bot_move', return_value=3):
        move = game_server.get_bot_move()
        assert isinstance(move, int)
        assert 0 <= move <= 6  # Valid column range


def test_get_bot_move_no_session():
    game_server = GameServer()
    with pytest.raises(IncorrectGameStateException) as exc_info:
        game_server.get_bot_move()
    
    assert "No game session exists" in str(exc_info.value)
