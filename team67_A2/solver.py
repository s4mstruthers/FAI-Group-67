"""
A small sudoku solver for team 67's A2 agent (Knuth's "Algorithm X").

Why we need our own solver
--------------------------
The oracle rejects every move that makes the puzzle unsolvable ("taboo"), and
a rejected move costs us the turn. If we know ONE complete solution of the
current board, then playing the solution's value in a cell can never be
rejected: the puzzle obviously still has a solution afterwards. (We are not
allowed to call the course's bin/solve_sudoku, so we solve it ourselves.)

Sudoku as an "exact cover" problem
----------------------------------
A CHOICE is "put value v in cell k". A solved sudoku is a set of choices that
satisfies every one of these CONSTRAINTS exactly once:

    ('cell', k)      cell k contains exactly one value
    ('row', r, v)    row r contains value v exactly once
    ('col', c, v)    column c contains value v exactly once
    ('block', b, v)  block b contains value v exactly once

Algorithm X repeatedly picks the constraint that the fewest remaining choices
can satisfy, tries each of those choices, and backtracks on a dead end. Picking
the most restricted constraint first is what keeps the search small: a cell
with a single possible value, or a value with a single possible place in a
row, is filled in immediately; a constraint with zero choices is a dead end.

The dictionary-based formulation below follows Ali Assaf's well known compact
implementation (https://www.cs.mcgill.ca/~aassaf9/python/algorithm_x.html).
"""

import random
from typing import List, Optional


class _OutOfBudget(Exception):
    """Raised when one solving attempt has used up its node budget."""


def solve(values: List[int], m: int, n: int) -> Optional[List[int]]:
    """
    Solve a sudoku with regions of m rows by n columns.

    Backtracking occasionally gets stuck in a hopeless part of the search tree
    (this only happens on the big 4x4 boards). The standard cure is a
    RANDOMISED RESTART: try the choices in a random order, give up after a
    node budget, and start again with a doubled budget. Because the budget
    keeps growing, the search is still complete: an unsolvable board is
    eventually proven unsolvable.

    @param values: The N*N board values in row-major order (0 = empty),
                   i.e. exactly SudokuBoard.squares.
    @return: A completely filled copy of `values`, or None if no solution exists.
    """
    budget = 1000
    while True:
        try:
            return _solve_once(values, m, n, budget)
        except _OutOfBudget:
            budget *= 2


def _solve_once(values: List[int], m: int, n: int, budget: int) -> Optional[List[int]]:
    """One Algorithm X run that may visit at most `budget` search nodes."""
    N = m * n

    # satisfies[choice] = the four constraints that the choice (cell, value) satisfies.
    satisfies = {}
    for k in range(N * N):
        r, c = divmod(k, N)
        b = (r // m) * m + c // n          # blocks are numbered row by row
        for v in range(1, N + 1):
            satisfies[(k, v)] = [('cell', k), ('row', r, v), ('col', c, v), ('block', b, v)]

    # open_constraints[constraint] = the choices that can still satisfy it.
    # A constraint is removed from this dict as soon as it has been satisfied.
    open_constraints = {}
    for choice, constraints in satisfies.items():
        for constraint in constraints:
            open_constraints.setdefault(constraint, set()).add(choice)

    def select(choice):
        """Make a choice: close its constraints and drop every conflicting choice."""
        removed = []
        for constraint in satisfies[choice]:
            for other in open_constraints[constraint]:
                # `other` satisfies a constraint that is now taken, so it can no
                # longer be chosen: remove it from all its other constraints.
                for other_constraint in satisfies[other]:
                    if other_constraint != constraint:
                        open_constraints[other_constraint].remove(other)
            removed.append(open_constraints.pop(constraint))
        return removed

    def deselect(choice, removed):
        """Exactly undo select(choice) (in reverse order)."""
        for constraint in reversed(satisfies[choice]):
            open_constraints[constraint] = removed.pop()
            for other in open_constraints[constraint]:
                for other_constraint in satisfies[other]:
                    if other_constraint != constraint:
                        open_constraints[other_constraint].add(other)

    # Enter the values that are already on the board.
    grid = list(values)
    for k, v in enumerate(values):
        if v:
            if any((k, v) not in open_constraints.get(constraint, ())
                   for constraint in satisfies[(k, v)]):
                return None                # the board itself already breaks rule C0
            select((k, v))

    nodes = 0

    def search() -> bool:
        """Fill the remaining cells of `grid`; return True on success."""
        nonlocal nodes
        if not open_constraints:
            return True                    # every constraint satisfied: solved
        nodes += 1
        if nodes > budget:
            raise _OutOfBudget
        # The constraint with the fewest remaining choices (zero = dead end).
        constraint = min(open_constraints, key=lambda c: len(open_constraints[c]))
        choices = list(open_constraints[constraint])
        random.shuffle(choices)            # random order makes restarts useful
        for choice in choices:
            removed = select(choice)
            grid[choice[0]] = choice[1]
            if search():
                return True
            deselect(choice, removed)      # dead end: undo and try the next choice
        return False

    return grid if search() else None
