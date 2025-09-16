from typing import List
from connect4.client.ui_interface import UIInterface
from connect4.server.models import Checker
from connect4.server.game_server import GameStatus

class Colors:
    RED = '\033[91m'
    YELLOW = '\033[93m'
    RESET = '\033[0m'
    BOLD = '\033[1m'


class TerminalUI(UIInterface):
    def display_board(self, board_state: List[List[Checker]]) -> None:
        rows = len(board_state)
        cols = len(board_state[0]) if rows > 0 else 0

        print("\nCurrent board state:\n")

        print("    " + "   ".join(str(c) for c in range(cols)))
        print("  +" + "---+" * cols)

        # Board rows
        for r, row in enumerate(board_state):
            display_row = []
            for cell in row:
                if cell == Checker.RED:
                    display_row.append(f"{Colors.RED}{Colors.BOLD}R{Colors.RESET}")
                elif cell == Checker.YELLOW:
                    display_row.append(f"{Colors.YELLOW}{Colors.BOLD}Y{Colors.RESET}")
                else:
                    display_row.append(" ")
            
            print(f"{r} | " + " | ".join(display_row) + " |")
            print("  +" + "---+" * cols)

    def display_game_status(self, status: GameStatus) -> None:
        print(f"\nGame Status: {status.state.value}")
        
        if status.players:
            print("\nPlayers:")
            for player in status.players:
                player_type = "Bot" if player.is_bot else "Human"
                score = status.scores.get(player.id, 0)
                current_marker = " <- Current turn" if status.current_player_id == player.id else ""
                
                checker_symbol = self._get_checker_symbol(player.checker)
                
                print(f"  {player.name} ({player_type}) - {checker_symbol} {player.checker.name} - Score: {score}{current_marker}")

    def announce_winner(self, winner_name: str) -> None:
        print(f"\nCongratulations {winner_name}! You have won the game!\n")

    def announce_draw(self) -> None:
        print("\nIt is a draw!\n")

    def announce_current_turn(self, player_name: str, checker_name: str) -> None:
        print(f"\nIt is {player_name} turn ({checker_name} checker)\n")

    def announce_assigned_checker(self, checker: Checker):
        checker_symbol = self._get_checker_symbol(checker)

        print(f"You were assigned {checker_symbol} checker")

    def get_player_name(self) -> str:
        while True:
            name = input("Please enter your name: ").strip()
            if name:
                return name
            print("Please enter a valid name.")

    def get_player_move(self, player_name: str, checker_name: str, max_column: int) -> int:
        while True:
            try:
                column_input = input(f"{player_name}, please select column to drop {checker_name} checker (0-{max_column}): ")
                column = int(column_input)
                if 0 <= column <= max_column:
                    return column
                else:
                    print(f"Column must be between 0 and {max_column}")
            except ValueError:
                print("Please enter a valid number")

    def ask_continue_game(self) -> bool:
        while True:
            response = input("Do you want to play another round: (Y/N): ").strip().lower()
            if response in ['y', 'yes']:
                return True
            elif response in ['n', 'no']:
                return False
            else:
                print("Please enter Y or N")

    def ask_game_with_bot(self) -> bool:
        while True:
            response = input("Do you want to play with bot or human: (B/H): ").strip().lower()
            if response in ['b', 'bot']:
                return True
            elif response in ['h', 'human']:
                return False
            else:
                print("Please enter h (for human) or b (for bot)")

    def display_error(self, error_message: str) -> None:
        print(f"\nError: {error_message}\n")

    def display_bot_move(self, bot_name: str, column: int, checker_name: str) -> None:
        print(f"\n{bot_name} plays column {column} ({checker_name} checker)")

    def display_welcome(self) -> None:
        print("Welcome to Connect4!")
        print("=" * 20)

    def display_goodbye(self) -> None:
        print("\nThanks for playing Connect4! Goodbye!\n")

    def _get_checker_symbol(self, checker: Checker) -> str:
        if checker.name == "RED":
            return f"{Colors.RED}{Colors.BOLD}R{Colors.RESET}"
        elif checker.name == "YELLOW":
            return f"{Colors.YELLOW}{Colors.BOLD}Y{Colors.RESET}"
        else:
            return " "
