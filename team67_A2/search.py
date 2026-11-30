"""
Alpha-beta search on the cell game (see game.py) with iterative deepening.

Compared with our A1 search this adds four standard techniques:

* Negamax formulation. A position's value is always "future points of the
  player to move minus future points of the opponent". One function then
  serves both players: my value of a move = points it scores - the opponent's
  value of the resulting position.

* Move ordering. Alpha-beta prunes most when good moves are tried first, so
  we try (1) the best move remembered from an earlier, shallower search,
  (2) moves that score points, (3) moves that give nothing away, (4) the rest.

* Transposition table. The same position is reached through many different
  move orders. We remember each searched position's result and reuse it.

* Quiescence search. Stopping the search while a region is one cell from
  completion would misjudge the position (someone is about to score), so at
  the depth limit we keep following scoring moves until the position is quiet.
"""

import math
import random

from .evaluation import evaluate, DEFAULT_WEIGHTS
from .game import Position

# Kinds of transposition-table entries: is the stored value exact, or only a
# bound because alpha-beta cut the search of that position short?
EXACT, LOWER_BOUND, UPPER_BOUND = 0, 1, 2

# Special "cell" reported through on_best when the best choice is to pass the
# turn on purpose (see AlphaBetaSearch.run).
PASS = -1

# Forget the table when it gets this big (keeps memory use bounded).
MAX_TABLE_SIZE = 1_000_000


class AlphaBetaSearch:
    """Searches one position; reports every improved choice through `on_best`."""

    def __init__(self, pos: Position, on_best, weights=DEFAULT_WEIGHTS):
        """
        @param pos: The position to search (modified during search, restored after).
        @param on_best: Function called as on_best(cell) whenever the search
                        finds a new best cell for the player to move.
        @param weights: Evaluation weights, see evaluation.py.
        """
        self.pos = pos
        self.on_best = on_best
        self.weights = weights
        self.table = {}                 # position key -> (depth, kind, value, best cell)
        self.used_evaluation = False    # did the last iteration stop before the game's end?

    def run(self, player: int, allow_pass: bool = False, max_depth: int = None) -> None:
        """
        Iterative deepening for `player`: search 1 move ahead, then 2, ...
        The framework kills us when the time is up, so we simply keep going
        and report the best cell found so far after every improvement.

        @param allow_pass: Also consider passing the turn (reported as PASS).
            A player can pass on purpose by proposing a move that the oracle
            will reject: nothing is placed and the opponent must move. This
            changes who makes the LAST moves of the game, which are the most
            valuable ones (the final cell alone completes three regions, 7
            points). We only do it when the rest of the game has been searched
            to the very end, so the decision rests on exact values.
        @param max_depth: Optional depth limit; used for tests.
        """
        pos = self.pos
        moves = self._ordered_moves(pos.reach[player] & pos.empty, shuffle=True)
        if not moves:
            return
        opponent = 3 - player
        depth = 0
        while max_depth is None or depth < max_depth:
            depth += 1
            self.used_evaluation = False
            alpha = -math.inf           # value of the best move found at this depth
            best = moves[0]
            for cell in moves:
                points = pos.play(cell, player)
                value = points - self._negamax(opponent, depth - 1, -math.inf, points - alpha, False)
                pos.undo()
                if value > alpha:
                    alpha, best = value, cell
                    # Safe to report mid-iteration: the previous best move is
                    # always searched first, so `cell` beats it at this depth.
                    self.on_best(cell)
            # Search the best move first in the next, deeper iteration.
            moves.remove(best)
            moves.insert(0, best)
            if not self.used_evaluation:
                # Every line was played to the end, so `alpha` is the exact
                # value of our best move. Is passing even better? If we pass,
                # the opponent is to move in this same position.
                if allow_pass:
                    remaining = pos.empty.bit_count()
                    if -self._negamax(opponent, remaining, -math.inf, -alpha, False) > alpha:
                        self.on_best(PASS)
                break

    def rank_moves(self, player: int, depth: int) -> list:
        """
        Search EVERY move of `player` to the same fixed depth and return the
        cells sorted from best to worst. (run() only knows its best move
        exactly: alpha-beta cuts the search of the others short.)
        """
        pos = self.pos
        values = {}
        for cell in self._ordered_moves(pos.reach[player] & pos.empty, shuffle=True):
            points = pos.play(cell, player)
            values[cell] = points - self._negamax(3 - player, depth - 1, -math.inf, math.inf, False)
            pos.undo()
        return sorted(values, key=values.get, reverse=True)

    # ------------------------------------------------------------------
    def _negamax(self, player: int, depth: int, alpha: float, beta: float, passed: bool) -> float:
        """
        Value of the current position for `player` (who is to move), searching
        `depth` more moves. Only values strictly between alpha and beta matter
        to the caller, which is what allows pruning.
        `passed` is True if the previous player had no square to play on.
        """
        pos = self.pos
        allowed = pos.reach[player] & pos.empty
        if not allowed:
            # No playable square: the turn is skipped (as the framework does).
            # If the opponent could not move either, the game is over.
            if passed:
                return 0
            return -self._negamax(3 - player, depth, -beta, -alpha, True)

        quiescence = depth <= 0
        key = (pos.empty, allowed, pos.reach[3 - player] & pos.empty, player)
        remembered_cell = None

        if quiescence:
            # "Stand pat": the player may also decline to capture, so the
            # static evaluation is a lower bound on the position's value.
            self.used_evaluation = True
            best = evaluate(pos, player, self.weights)
            if best >= beta or 1 not in pos.left:
                return best             # cut-off, or quiet (no region is one cell from done)
            alpha = max(alpha, best)
        else:
            entry = self.table.get(key)
            if entry is not None:
                entry_depth, kind, value, remembered_cell = entry
                if entry_depth >= depth:
                    if kind == EXACT \
                            or (kind == LOWER_BOUND and value >= beta) \
                            or (kind == UPPER_BOUND and value <= alpha):
                        return value
            best = -math.inf

        original_alpha = alpha
        best_cell = None
        opponent = 3 - player
        for cell in self._ordered_moves(allowed, remembered_cell, scoring_only=quiescence):
            points = pos.play(cell, player)
            # The opponent's window is ours seen from the other side, shifted
            # by the points this move scores.
            value = points - self._negamax(opponent, depth - 1, points - beta, points - alpha, False)
            pos.undo()
            if value > best:
                best, best_cell = value, cell
                if best > alpha:
                    alpha = best
                    if alpha >= beta:
                        break           # cut-off: the opponent will avoid this position

        if not quiescence:
            if best <= original_alpha:
                kind = UPPER_BOUND      # no move reached alpha: true value is at most `best`
            elif best >= beta:
                kind = LOWER_BOUND      # cut off: true value is at least `best`
            else:
                kind = EXACT
            if len(self.table) >= MAX_TABLE_SIZE:
                self.table.clear()
            self.table[key] = (depth, kind, best, best_cell)
        return best

    def _ordered_moves(self, allowed: int, first: int = None,
                       scoring_only: bool = False, shuffle: bool = False) -> list:
        """
        Return the cells in `allowed`, most promising first.

        @param first: A cell to try before all others (from the transposition table).
        @param scoring_only: Keep only moves that score points (quiescence search).
        @param shuffle: Break ties randomly (used at the root for variety).
        """
        left, regions = self.pos.left, self.pos.regions
        ranked = []
        while allowed:
            lowest = allowed & -allowed
            allowed ^= lowest
            cell = lowest.bit_length() - 1
            a, b, c = regions[cell]
            la, lb, lc = left[a], left[b], left[c]
            completed = (la == 1) + (lb == 1) + (lc == 1)   # regions this move completes
            if scoring_only and not completed:
                continue
            # A region with exactly 2 empty cells is "given away" by this move:
            # afterwards a single move (maybe the opponent's) completes it.
            given_away = (la == 2) + (lb == 2) + (lc == 2)
            rank = given_away - 4 * completed                # lower rank = try earlier
            if cell == first:
                rank = -100
            ranked.append((rank, random.random() if shuffle else 0, cell))
        ranked.sort()
        return [cell for _, _, cell in ranked]
