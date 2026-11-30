"""
Experiment agent (tuning): the hybrid, but alpha-beta ranks the cells with a
search 4 moves deep instead of 3.
"""

from team67_A2.sudokuai import SudokuAI as TeamAgent


class SudokuAI(TeamAgent):
    SEARCH = 'hybrid'
    RANK_DEPTH = 4
