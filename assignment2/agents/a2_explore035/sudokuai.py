"""
Experiment agent (tuning): the hybrid, but MCTS uses the exploration constant
0.35 instead of 0.7.
"""

from team67_A2 import mcts
from team67_A2.sudokuai import SudokuAI as TeamAgent


class SudokuAI(TeamAgent):
    SEARCH = 'hybrid'

    def compute_best_move(self, game_state) -> None:
        # EXPLORATION is a constant of the mcts module, not a class setting.
        # The framework computes every move in a process of its own, so
        # changing it here does not affect the opponent's agent.
        mcts.EXPLORATION = 0.35
        super().compute_best_move(game_state)
