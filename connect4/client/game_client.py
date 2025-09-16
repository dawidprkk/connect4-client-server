from connect4.client.ui_interface import UIInterface
from connect4.server.models import GameState
from connect4.server.game_server import GameServer, MoveRequest


class GameClient:
    def __init__(self, ui: UIInterface, game_server: GameServer):
        self.ui = ui
        self.game_server = game_server

    def start_new_game(self) -> None:
        self.ui.display_welcome()
        self.game_server.create_game()

        player_name = self.ui.get_player_name()
        player = self.game_server.add_player(player_name)
        self.ui.announce_assigned_checker(player.checker)

        self._run_game_loop()

    def _run_game_loop(self) -> None:
        should_continue = True

        while should_continue:
            self._play_round()

            status = self.game_server.get_game_status()
            self.ui.display_game_status(status)

            should_continue = self.ui.ask_continue_game()

            if should_continue:
                self.game_server.reset_game()

        self.ui.display_goodbye()

    def _play_round(self) -> None:
        status = self.game_server.get_game_status()

        self.ui.display_board(status.board_state)

        while status.state == GameState.IN_PROGRESS:
            current_player = self._get_current_player(status)

            if current_player.is_bot:
                self._handle_bot_turn(current_player)
            else:
                self._handle_human_turn(status, current_player)

            status = self.game_server.get_game_status()

        self._display_game_results(status)

    def _handle_human_turn(self, status, current_player) -> None:
        self.ui.announce_current_turn(current_player.name, current_player.checker.name)

        while True:
            try:
                column = self.ui.get_player_move(
                    current_player.name,
                    current_player.checker.name,
                    len(status.board_state[0]) - 1
                )

                move_request = MoveRequest(player_id=current_player.id, column=column)
                response = self.game_server.make_move(move_request)

                if response.success:
                    self.ui.display_board(response.game_status.board_state)
                    break
                else:
                    self.ui.display_error(response.error_message)

            except Exception as e:
                self.ui.display_error(f"Unexpected error: {str(e)}")

    def _handle_bot_turn(self, current_player) -> None:
        self.ui.announce_current_turn(current_player.name, current_player.checker.name)

        column = self.game_server.get_bot_move()

        self.ui.display_bot_move(current_player.name, column, current_player.checker.name)

        move_request = MoveRequest(player_id=current_player.id, column=column)
        response = self.game_server.make_move(move_request)

        self.ui.display_board(response.game_status.board_state)


    def _display_game_results(self, status) -> None:
        if status.winner_id:
            winner = self._get_player_by_id(status, status.winner_id)
            self.ui.announce_winner(winner.name)
        elif status.is_draw:
            self.ui.announce_draw()

    def _get_current_player(self, status):
        for player in status.players:
            if player.id == status.current_player_id:
                return player
        return None

    def _get_player_by_id(self, status, player_id):
        for player in status.players:
            if player.id == player_id:
                return player
        return None
