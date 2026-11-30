"""
A fast, simplified model of competitive sudoku: the "cell game".

The abstraction (this is the central idea of our A2 agent)
---------------------------------------------------------
The oracle guarantees that the board always stays solvable, so EVERY empty
cell can always be filled with *some* accepted value (the value it has in any
solution of the current board; solver.py finds one). Which value is written is
irrelevant for the rest of the game: points depend only on WHICH cells are
filled, and the allowed squares depend only on WHO filled them.

So while searching we forget about values altogether. A move is just "the
player to move fills cell x". Compared with A1 this
  * divides the branching factor by up to N (one move per cell, not per value),
  * never considers a move the oracle would reject, and
  * makes moves cheap to play and undo (a few integer operations, no deepcopy).

Representation: bitboards
-------------------------
A set of cells is stored as one Python integer in which bit number
`r * W + c` stands for the cell in row r and column c. We use W = N + 1, i.e.
every row gets one unused "padding" bit at its end. Thanks to the padding,
shifting a set by 1 bit moves every cell one column sideways without wrapping
around to the neighbouring row, so "all neighbours of a set of cells" is a
handful of shifts (see grow()). A cell is identified by its bit number.
"""

from typing import List

from competitive_sudoku.sudoku import GameState, Square

# Points for completing 0, 1, 2 or 3 regions with a single move (game rules).
POINTS = (0, 1, 3, 7)


def cells_of(mask: int) -> List[int]:
    """Return the cells (bit numbers) contained in a bitboard, lowest first."""
    cells = []
    while mask:
        lowest = mask & -mask                 # isolates the lowest set bit
        cells.append(lowest.bit_length() - 1)
        mask ^= lowest
    return cells


class Position:
    """
    The state of the cell game.

    Attributes that change during play:
      empty      bitboard of the empty cells
      reach      reach[p] = bitboard of all cells player p is entitled to play
                 on (start cells + everything adjacent to p's own cells),
                 whether or not they are still empty. The squares player p may
                 play on right now are therefore  reach[p] & empty.
      left       left[region] = number of empty cells in that region. Region
                 ids: rows are 0..N-1, columns N..2N-1, blocks 2N..3N-1.
    """

    def __init__(self, game_state: GameState):
        board = game_state.board
        m, n, N = board.m, board.n, board.N
        W = N + 1                              # row width including the padding bit
        self.N, self.W = N, W

        # Static lookup tables, indexed by cell (padding cells stay unused).
        self.regions = [None] * (N * W)        # cell -> (row id, column id, block id)
        self.neighbours = [0] * (N * W)        # cell -> bitboard of its (up to 8) neighbours
        self.region_cells = [0] * (3 * N)      # region id -> bitboard of its cells
        self.all_cells = 0                     # bitboard of every real cell

        self.empty = 0
        self.left = [0] * (3 * N)
        for r in range(N):
            for c in range(N):
                cell = r * W + c
                ids = (r, N + c, 2 * N + (r // m) * m + c // n)
                self.regions[cell] = ids
                self.all_cells |= 1 << cell
                for region in ids:
                    self.region_cells[region] |= 1 << cell
                for nr in range(max(r - 1, 0), min(r + 2, N)):
                    for nc in range(max(c - 1, 0), min(c + 2, N)):
                        if (nr, nc) != (r, c):
                            self.neighbours[cell] |= 1 << (nr * W + nc)
                if board.get((r, c)) == 0:
                    self.empty |= 1 << cell
                    for region in ids:
                        self.left[region] += 1

        # reach[0] is unused so that reach[1] and reach[2] match the player numbers.
        self.reach = [0, 0, 0]
        players = ((1, game_state.allowed_squares1, game_state.occupied_squares1),
                   (2, game_state.allowed_squares2, game_state.occupied_squares2))
        for player, start_squares, occupied in players:
            if start_squares is None:
                self.reach[player] = self.all_cells      # classic mode: no restriction
                continue
            for square in start_squares:
                self.reach[player] |= 1 << self.cell(square)
            for square in occupied or []:
                self.reach[player] |= self.neighbours[self.cell(square)]

        self._history = []                     # undo information of the moves played

    # ---- conversions between framework squares and our cell numbers -------
    def cell(self, square: Square) -> int:
        """(row, column) -> cell number."""
        return square[0] * self.W + square[1]

    def square(self, cell: int) -> Square:
        """Cell number -> (row, column)."""
        return divmod(cell, self.W)

    # ---- playing moves -------------------------------------------------------
    def play(self, cell: int, player: int) -> int:
        """Let `player` fill `cell`. Returns the points this move scores."""
        a, b, c = self.regions[cell]
        left = self.left
        # A region is completed if this cell was its last empty one.
        points = POINTS[(left[a] == 1) + (left[b] == 1) + (left[c] == 1)]
        left[a] -= 1
        left[b] -= 1
        left[c] -= 1
        self._history.append((cell, player, self.reach[player]))
        self.empty ^= 1 << cell
        self.reach[player] |= self.neighbours[cell]   # the neighbours become allowed
        return points

    def undo(self) -> None:
        """Take back the most recently played move."""
        cell, player, old_reach = self._history.pop()
        a, b, c = self.regions[cell]
        self.left[a] += 1
        self.left[b] += 1
        self.left[c] += 1
        self.empty ^= 1 << cell
        self.reach[player] = old_reach

    def to_move(self, preferred: int) -> int:
        """
        Who moves next if it is `preferred`'s turn? A player without a
        playable square is skipped; 0 means that nobody can move (game over).
        """
        if self.reach[preferred] & self.empty:
            return preferred
        if self.reach[3 - preferred] & self.empty:
            return 3 - preferred
        return 0

    # ---- geometry ------------------------------------------------------------
    def grow(self, mask: int) -> int:
        """Return `mask` plus all cells adjacent (also diagonally) to it."""
        mask |= (mask << 1) | (mask >> 1)                       # left and right
        mask |= (mask << self.W) | (mask >> self.W)             # up and down (+ diagonals)
        return mask & self.all_cells                            # drop padding / off-board bits
