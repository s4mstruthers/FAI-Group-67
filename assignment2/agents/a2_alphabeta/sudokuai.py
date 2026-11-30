"""Experiment agent: the A2 agent using alpha-beta search with the territory evaluation."""

from team67_A2.sudokuai import SudokuAI as TeamAgent


class SudokuAI(TeamAgent):
    SEARCH = 'alphabeta'
