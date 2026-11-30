"""
Experiment agent (ablation): the submitted A2 agent, but it never passes a
turn on purpose. A comparison with the full agent shows what the deliberate
pass is worth.
"""

from team67_A2.sudokuai import SudokuAI as TeamAgent


class SudokuAI(TeamAgent):
    ALLOW_PASS = False
