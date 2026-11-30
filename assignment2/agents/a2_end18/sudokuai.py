"""
Experiment agent (tuning): the hybrid, but alpha-beta takes over with 18 or
fewer empty cells instead of 14.
"""

from team67_A2.sudokuai import SudokuAI as TeamAgent


class SudokuAI(TeamAgent):
    SEARCH = 'hybrid'
    ENDGAME_CELLS = 18
