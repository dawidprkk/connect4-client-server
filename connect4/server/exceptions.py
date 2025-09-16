class ColumnOutOfRangeError(ValueError):
    def __init__(self, column: int, max_column: int):
        super().__init__(f"Column {column} is out of range, Must be between 0 and {max_column}")


class ColumnFullError(ValueError):
    def __init__(self, column: int):
        super().__init__(f"Column {column} is full")


class IncorrectGameStateException(ValueError):
    def __init__(self, incorrect_state_reason: str):
        super().__init__(f"The game is in an incorrect state {incorrect_state_reason}, please reset the game")