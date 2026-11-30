"""
Monte Carlo Tree Search (UCT) on the cell game (see game.py).

An alternative to alpha-beta that needs no hand-made evaluation function: the
value of a move is estimated by playing many fast, semi-random games
("playouts") to the very end and averaging how they end.

Each iteration has the four classic steps:
  1. Selection       walk down the tree, at every node taking the child with
                     the best UCB1 score (average result + exploration bonus);
  2. Expansion       add one new child for a move that was not tried yet;
  3. Simulation      play the game out with a simple playout policy;
  4. Backpropagation update the statistics of every node on the path.
"""

import math
import random

from .game import Position, cells_of

# Exploration constant of UCB1: higher = try rarely visited moves more often.
EXPLORATION = 0.7

# Number of playouts before the first move is reported.
FIRST_REPORT = 200


class Node:
    """A position in the search tree, reached by `mover` playing some cell."""
    __slots__ = ('mover', 'player', 'untried', 'children', 'visits', 'total')

    def __init__(self, mover: int, player: int, pos: Position):
        self.mover = mover          # who made the move leading here (0 for the root)
        self.player = player        # who is to move here (0 = game over)
        self.untried = cells_of(pos.reach[player] & pos.empty) if player else []
        random.shuffle(self.untried)
        self.children = {}          # cell -> Node
        self.visits = 0
        self.total = 0.0            # sum of playout rewards, from `mover`'s point of view


class MonteCarloSearch:
    """Searches one position; reports its current favourite through `on_best`."""

    def __init__(self, pos: Position, on_best, score_lead: int = 0):
        """
        @param pos: The position to search (modified during search, restored after).
        @param on_best: Function called as on_best(cell) with the currently
                        most visited cell for the player to move.
        @param score_lead: Current score of the player to move minus the
                           opponent's score (who is winning matters to MCTS).
        """
        self.pos = pos
        self.on_best = on_best
        self.score_lead = score_lead

    def run(self, player: int, candidates: list = None, max_playouts: int = None) -> None:
        """
        Run playouts until the framework stops us.

        @param candidates: If given, only these cells are considered for the
                           move to play now (deeper in the tree every move is
                           considered as usual).
        @param max_playouts: Optional limit; used for tests.
        """
        pos = self.pos
        root = Node(0, player, pos)
        if candidates is not None:
            root.untried = list(candidates)
        if not root.untried:
            return
        playouts = 0
        while max_playouts is None or playouts < max_playouts:
            playouts += 1
            node, path, played = root, [root], 0
            margin = self.score_lead    # points of `player` minus opponent's, updated as we go

            # 1. Selection: descend while the node is fully expanded.
            while not node.untried and node.children:
                log_visits = math.log(node.visits)
                cell, child = max(
                    node.children.items(),
                    key=lambda item: item[1].total / item[1].visits
                    + EXPLORATION * math.sqrt(log_visits / item[1].visits))
                points = pos.play(cell, node.player)
                margin += points if node.player == player else -points
                played += 1
                node = child
                path.append(node)

            # 2. Expansion: add one new child (unless the game is over here).
            if node.untried:
                cell = node.untried.pop()
                mover = node.player
                points = pos.play(cell, mover)
                margin += points if mover == player else -points
                played += 1
                child = Node(mover, pos.to_move(3 - mover), pos)
                node.children[cell] = child
                node = child
                path.append(node)

            # 3. Simulation: finish the game with the playout policy.
            to_move = node.player
            while to_move:
                cell = self._playout_move(to_move)
                points = pos.play(cell, to_move)
                margin += points if to_move == player else -points
                played += 1
                to_move = pos.to_move(3 - to_move)

            for _ in range(played):     # restore the position
                pos.undo()

            # 4. Backpropagation. Reward in [0, 1] for the root player: 0.5 is
            #    a draw, and winning by more is (slightly) better.
            reward = 0.5 + 0.5 * math.tanh(margin / 5)
            for visited in path:
                visited.visits += 1
                visited.total += reward if visited.mover == player else 1 - reward

            # Report the most visited move so far (not before the statistics
            # mean something).
            if playouts % 50 == 0 and playouts >= FIRST_REPORT:
                self.on_best(max(root.children, key=lambda c: root.children[c].visits))

    def _playout_move(self, player: int) -> int:
        """
        Playout policy: mostly random, with the two instincts every sensible
        player has. (1) Take points when you can. (2) Otherwise prefer a cell
        that does not leave a region one move from completion.
        """
        pos = self.pos
        left, regions = pos.left, pos.regions
        cells = cells_of(pos.reach[player] & pos.empty)
        if 1 in left:                   # some region can be completed right now
            best_cell, best_completed = None, 0
            for cell in cells:
                a, b, c = regions[cell]
                completed = (left[a] == 1) + (left[b] == 1) + (left[c] == 1)
                if completed > best_completed:
                    best_cell, best_completed = cell, completed
            if best_cell is not None:
                return best_cell
        for _ in range(3):              # a few tries to find a harmless cell
            cell = random.choice(cells)
            a, b, c = regions[cell]
            if left[a] != 2 and left[b] != 2 and left[c] != 2:
                return cell
        return cell
