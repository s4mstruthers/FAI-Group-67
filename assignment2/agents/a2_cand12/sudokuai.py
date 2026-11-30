"""
Experiment agent (tuning): the hybrid, but MCTS chooses among alpha-beta's
best 12 cells instead of 6.
"""

from team67_A2.sudokuai import SudokuAI as TeamAgent


class SudokuAI(TeamAgent):
    SEARCH = 'hybrid'
    CANDIDATES = 12
