"""
Experiment agent (ablation): the A2 alpha-beta agent WITHOUT the territory
evaluation. With all weights at zero a position is judged by points only,
exactly like our A1 evaluation, so a comparison with the full agent shows
what the territory heuristics add.
"""

from team67_A2.sudokuai import SudokuAI as TeamAgent


class SudokuAI(TeamAgent):
    SEARCH = 'alphabeta'
    WEIGHTS = (0.0, 0.0, 0.0)
