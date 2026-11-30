"""Experiment agent: the A2 agent using Monte Carlo tree search only."""

from team67_A2.sudokuai import SudokuAI as TeamAgent


class SudokuAI(TeamAgent):
    SEARCH = 'mcts'
