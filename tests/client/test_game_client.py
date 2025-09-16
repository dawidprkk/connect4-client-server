from unittest.mock import Mock

from connect4.client.game_client import GameClient
from connect4.client.ui_interface import UIInterface
from connect4.server.game_server import GameServer
from connect4.server.models import (
    GameStatus, GameState, PlayerInfo, Checker, MoveSuccessResponse
)


def test_start_new_game_with_bot_turn():
    ui = Mock(spec=UIInterface)
    game_server = Mock(spec=GameServer)
    client = GameClient(ui, game_server)

    human_player = PlayerInfo(id="player_1", name="Human", checker=Checker.RED, is_bot=False)
    bot_player = PlayerInfo(id="bot_1", name="Bot", checker=Checker.YELLOW, is_bot=True)

    game_server.add_player.return_value = human_player
    ui.get_player_name.return_value = "Human"

    bot_turn_status = GameStatus(
        state=GameState.IN_PROGRESS,
        current_player_id="bot_1",
        board_state=[[None for _ in range(7)] for _ in range(6)],
        players=[human_player, bot_player]
    )

    finished_status = GameStatus(
        state=GameState.FINISHED,
        current_player_id="bot_1",
        board_state=[[None for _ in range(7)] for _ in range(6)],
        players=[human_player, bot_player],
        winner=bot_player
    )

    game_server.get_game_status.side_effect = [
        bot_turn_status,  # initial status (bot's turn)
        finished_status,  # status after bot move
        finished_status  # final status for display
    ]

    game_server.get_bot_move.return_value = 4
    move_response = MoveSuccessResponse(game_status=finished_status)
    game_server.make_move.return_value = move_response

    ui.ask_continue_game.return_value = False

    client.start_new_game()

    game_server.get_bot_move.assert_called_once()
    ui.display_bot_move.assert_called_once_with("Bot", 4, "YELLOW")
    ui.announce_winner.assert_called_once_with("Bot")


def test_start_new_game_finished_simple_game_flow():
    ui = Mock(spec=UIInterface)
    game_server = Mock(spec=GameServer)
    client = GameClient(ui, game_server)

    player = PlayerInfo(id="player_1", name="Human", checker=Checker.RED, is_bot=False)
    game_server.add_player.return_value = player
    ui.get_player_name.return_value = "Human"

    finished_status = GameStatus(
        state=GameState.FINISHED,
        current_player_id=None,
        board_state=[[None for _ in range(7)] for _ in range(6)],
        players=[player],
        winner=player
    )

    game_server.get_game_status.side_effect = [
        finished_status,
        finished_status
    ]

    ui.ask_continue_game.return_value = False

    client.start_new_game()

    ui.display_welcome.assert_called_once()
    game_server.create_game.assert_called_once()
    ui.announce_winner.assert_called_once_with("Human")



def test_start_new_game_with_draw():
    ui = Mock(spec=UIInterface)
    game_server = Mock(spec=GameServer)
    client = GameClient(ui, game_server)

    player1 = PlayerInfo(id="player_1", name="Player1", checker=Checker.RED, is_bot=False)
    player2 = PlayerInfo(id="player_2", name="Player2", checker=Checker.YELLOW, is_bot=True)

    game_server.add_player.return_value = player1
    ui.get_player_name.return_value = "Player1"

    draw_status = GameStatus(
        state=GameState.FINISHED,
        current_player_id=None,
        board_state=[[Checker.RED for _ in range(7)] for _ in range(6)],
        players=[player1, player2],
        is_draw=True
    )

    game_server.get_game_status.side_effect = [
        draw_status,  # game ends immediately in draw
        draw_status
    ]

    ui.ask_continue_game.return_value = False

    client.start_new_game()

    ui.announce_draw.assert_called_once()


def test_start_new_game_multiple_rounds():
    ui = Mock(spec=UIInterface)
    game_server = Mock(spec=GameServer)
    client = GameClient(ui, game_server)

    player = PlayerInfo(id="player_1", name="Player", checker=Checker.RED, is_bot=False)
    game_server.add_player.return_value = player
    ui.get_player_name.return_value = "Player"

    finished_status = GameStatus(
        state=GameState.FINISHED,
        current_player_id=None,
        board_state=[[None for _ in range(7)] for _ in range(6)],
        players=[player],
        winner=player
    )

    game_server.get_game_status.side_effect = [
        finished_status,
        finished_status,
        finished_status,
        finished_status
    ]

    ui.ask_continue_game.side_effect = [True, False]

    client.start_new_game()

    game_server.reset_game.assert_called_once()
    assert ui.ask_continue_game.call_count == 2