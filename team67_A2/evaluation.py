"""
Heuristic evaluation of a cell-game position (see game.py) for the search.

The search adds up the points that are actually scored along a line of play.
When it has to stop before the end of the game, evaluate() estimates how the
REST of the game will go. Because points are only scored at the very end of a
region's life, the early and middle game are about TERRITORY, so that is what
we measure:

1. Sure regions. A cell is PRIVATE to a player if only that player can ever
   reach it (the opponent is walled off). If an unfinished region contains a
   private cell of ours and no private cell of the opponent, we can simply keep
   our private cell for last, so the points for that region are ours.

2. Private cells. Every private cell is also a free "waiting move": late in
   the game, the player who runs out of harmless moves first has to give
   regions away, so spare moves are valuable.

3. Nearer cells. Before any wall is closed nothing is private yet. Then we
   count the cells each player can get to first (a "Voronoi" count); this
   rewards advancing and cutting the opponent off.
"""

from .game import Position

# Default weights, in points: (sure region, private cell, nearer cell).
DEFAULT_WEIGHTS = (1.0, 0.1, 0.05)


def evaluate(pos: Position, player: int, weights=DEFAULT_WEIGHTS) -> float:
    """
    Estimate (future points of `player`) - (future points of the opponent).

    Both players' sets of playable cells are expanded outwards, one step in
    every direction per round, through the empty cells (a breadth-first
    search on bitboards). `mine` / `theirs` grow into the sets of all cells
    each player can ever reach; `nearer_*` collect the cells a player reaches
    in strictly fewer steps than the other.
    """
    region_weight, private_weight, nearer_weight = weights
    empty = pos.empty
    mine = pos.reach[player] & empty
    theirs = pos.reach[3 - player] & empty
    nearer_mine = mine & ~theirs
    nearer_theirs = theirs & ~mine

    while True:
        new_mine = pos.grow(mine) & empty & ~mine
        new_theirs = pos.grow(theirs) & empty & ~theirs
        if not (new_mine or new_theirs):
            break                                        # nothing left to expand
        nearer_mine |= new_mine & ~(theirs | new_theirs)
        nearer_theirs |= new_theirs & ~(mine | new_mine)
        mine |= new_mine
        theirs |= new_theirs

    value = nearer_weight * (nearer_mine.bit_count() - nearer_theirs.bit_count())

    private_mine = mine & ~theirs                        # only we can ever fill these
    private_theirs = theirs & ~mine
    if private_mine or private_theirs:
        value += private_weight * (private_mine.bit_count() - private_theirs.bit_count())
        for region, cells in enumerate(pos.region_cells):
            if pos.left[region]:                         # region not yet completed
                ours = cells & private_mine
                opponents = cells & private_theirs
                if ours and not opponents:
                    value += region_weight
                elif opponents and not ours:
                    value -= region_weight
    return value
