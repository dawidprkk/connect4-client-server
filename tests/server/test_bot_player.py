import pytest
from unittest.mock import Mock, patch

from connect4.server.bot_player import BotPlayer, BasicBotStrategy, BotStrategy
from connect4.server.game_board import GameBoard
from connect4.server.models import Checker, Position
from connect4.server.move_evaluator import MoveEvaluator, MoveResult


def test_basic_bot_strategy_get_move_winning_move():
    move_evaluator = Mock(spec=MoveEvaluator)
    strategy = BasicBotStrategy(move_evaluator)
    board = Mock(spec=GameBoard)
    board.columns = 7
    
    board_state = [[None for _ in range(7)] for _ in range(6)]
    board.get_board_state.return_value = board_state
    
    with patch.object(strategy, '_would_win') as mock_would_win:
        def wins_on_col_3(board, col, checker, me):
            return col == 3
        mock_would_win.side_effect = wins_on_col_3
        
        move = strategy.get_move(board, Checker.RED)
        assert move == 3


def test_basic_bot_strategy_get_move_blocking_move():
    move_evaluator = Mock(spec=MoveEvaluator)
    strategy = BasicBotStrategy(move_evaluator)
    board = Mock(spec=GameBoard)
    board.columns = 7

    board_state = [[None for _ in range(7)] for _ in range(6)]
    board.get_board_state.return_value = board_state
    
    with patch.object(strategy, '_would_win') as mock_would_win:
        def would_win_side_effect(b, col, checker, me):
            return checker == Checker.YELLOW and col == 5
        mock_would_win.side_effect = would_win_side_effect
        
        move = strategy.get_move(board, Checker.RED)
        assert move == 5


def test_basic_bot_strategy_get_move_center_preference():
    move_evaluator = Mock(spec=MoveEvaluator)
    strategy = BasicBotStrategy(move_evaluator)
    board = Mock(spec=GameBoard)
    board.columns = 7

    board_state = [[None for _ in range(7)] for _ in range(6)]
    board.get_board_state.return_value = board_state

    center_col = 3
    with patch.object(strategy, '_would_win', return_value=False):
        move = strategy.get_move(board, Checker.RED)
        assert move == center_col


def test_basic_bot_strategy_get_move_random_fallback():
    move_evaluator = Mock(spec=MoveEvaluator)
    strategy = BasicBotStrategy(move_evaluator)
    board = Mock(spec=GameBoard)
    board.columns = 7
    
    board_state = [[None for _ in range(7)] for _ in range(6)]
    for col in range(1, 6):
        board_state[0][col] = Checker.RED
    board.get_board_state.return_value = board_state
    
    with patch.object(strategy, '_would_win', return_value=False):
        with patch('connect4.server.bot_player.random.choice', return_value=0) as mock_choice:
            move = strategy.get_move(board, Checker.RED)
            assert move == 0
            mock_choice.assert_called_once_with([0, 6])  # Only edge columns available


def test_basic_bot_strategy_get_move_no_valid_moves():
    move_evaluator = Mock(spec=MoveEvaluator)
    strategy = BasicBotStrategy(move_evaluator)
    board = Mock(spec=GameBoard)
    board.columns = 7
    
    board_state = [[Checker.RED for _ in range(7)] for _ in range(6)]
    board.get_board_state.return_value = board_state
    
    with pytest.raises(RuntimeError) as exc_info:
        strategy.get_move(board, Checker.RED)
    
    assert "No valid moves available for the bot" in str(exc_info.value)


def test_bot_player_get_move():
    strategy = Mock(spec=BotStrategy)
    strategy.get_move.return_value = 4
    bot_player = BotPlayer(strategy)
    board = Mock(spec=GameBoard)
    
    move = bot_player.get_move(board, Checker.RED)
    
    assert move == 4
    strategy.get_move.assert_called_once_with(board, Checker.RED)


def test_basic_bot_strategy_integration():
    move_evaluator = MoveEvaluator()
    strategy = BasicBotStrategy(move_evaluator)
    board = GameBoard(move_evaluator, rows=6, columns=7)
    
    move = strategy.get_move(board, Checker.RED)
    assert isinstance(move, int)
    assert 0 <= move < 7


def test_bot_player_integration():
    move_evaluator = MoveEvaluator()
    strategy = BasicBotStrategy(move_evaluator)
    bot_player = BotPlayer(strategy)
    board = GameBoard(move_evaluator, rows=6, columns=7)
    
    move = bot_player.get_move(board, Checker.RED)
    assert isinstance(move, int)
    assert 0 <= move < 7
