# Connect 4: client-server

[![tests](https://github.com/dawidprkk/connect4-client-server/actions/workflows/tests.yml/badge.svg)](https://github.com/dawidprkk/connect4-client-server/actions/workflows/tests.yml)

A terminal Connect 4 game where you play against a bot. The code is split into a **server** that owns the game rules and state, and a **client** that only talks to the server and draws the board.

```
    0   1   2   3   4   5   6
  +---+---+---+---+---+---+---+
0 |   |   |   |   |   |   |   |
  ...
5 |   |   | Y | R |   |   |   |
  +---+---+---+---+---+---+---+
```

## How it is built

```
connect4/
├── server/                 game rules and state
│   ├── game_server.py      entry point the client calls (create game, add player, move, reset)
│   ├── game_session.py     players, turns and scores for one game
│   ├── game_board.py       the 6x7 grid and move checks
│   ├── move_evaluator.py   detects a win (4 in a row in any direction) or a draw
│   ├── bot_player.py       bot with a pluggable strategy
│   └── models.py           request/response and state types
└── client/                 user interface
    ├── game_client.py      game loop; uses only the server API
    ├── ui_interface.py     abstract UI, so a new UI can replace the terminal one
    └── terminal_ui.py      coloured terminal UI
```

Design choices:

- **Client and server are separate.** The client never touches the board directly. It sends a `MoveRequest` and gets back a success or failure response. This makes it easy to put a network layer (HTTP, WebSocket) between them later.
- **The UI is an interface.** `GameClient` depends on `UIInterface`, not on the terminal. Tests use a mock UI.
- **The bot strategy is pluggable.** `BasicBotStrategy` wins if it can, blocks you if you are about to win, and otherwise prefers the centre columns. A new strategy only needs to implement `BotStrategy.get_move`.

## Run it

Requires Python 3.9+.

With [uv](https://docs.astral.sh/uv/):

```bash
uv run python -m connect4
```

Or with pip:

```bash
pip install -e .
connect4
```

## Tests

```bash
uv run pytest
```

There are 50 tests covering the board, the win/draw checks, the bot, the game session, the server API and the client loop. GitHub Actions runs them on Python 3.9 and 3.12 on every push.
