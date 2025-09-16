from connect4.client.game_client import GameClient
from connect4.client.terminal_ui import TerminalUI
from connect4.server.game_server import GameServer


def main():
    game_server = GameServer()
    ui = TerminalUI()

    client = GameClient(ui, game_server)

    try:
        client.start_new_game()
    except KeyboardInterrupt:
        print("\n\nGame interrupted by user Goodbye!")
    except Exception as e:
        print(f"\nUnexpected error occurred {e}")
        print("Please restart the game")


if __name__ == "__main__":
    main()