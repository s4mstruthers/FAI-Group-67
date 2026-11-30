"""Experiment agent: the A2 agent using Monte Carlo tree search, alpha-beta in the endgame."""

from team67_A2.sudokuai import SudokuAI as TeamAgent


class SudokuAI(TeamAgent):
    SEARCH = 'hybrid'
