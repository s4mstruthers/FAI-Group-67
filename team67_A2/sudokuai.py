"""
Team 67 - competitive sudoku AI for Assignment A2.

Entry point used by simulate_game.py. The framework runs compute_best_move()
in a separate process and kills it when the time per move runs out; the last
move passed to propose_move() is the one that gets played.

How a move is chosen
--------------------
1. Safety net: immediately propose any move that respects the sudoku rule C0
   and is not taboo, in case the time limit is extremely short.
2. Solve the sudoku (solver.py). From now on we only ever play the solution's
   value in a cell, which the oracle can never reject.
3. Decide WHICH cell to fill by searching the "cell game" (game.py), in which
   values no longer matter. The searches report better cells as they find
   them, and each report is forwarded to propose_move().

Three searches are available (setting SEARCH below):
  'alphabeta'  alpha-beta with a territory evaluation; strongest when there is
               little time per move.
  'mcts'       Monte Carlo tree search; needs no evaluation function but many
               playouts.
  'hybrid'     our final choice: alpha-beta quickly ranks all cells, MCTS then
               chooses among the best few; with few empty cells left,
               alpha-beta alone searches the game to its end.

Structure of this module:
  solver.py      - finds one solution of the current board
  game.py        - the cell game: fast position with play/undo
  evaluation.py  - territory-based evaluation of a position
  search.py      - alpha-beta search with iterative deepening
  mcts.py        - Monte Carlo tree search
  sudokuai.py    - ties everything together (this file)
"""

import competitive_sudoku.sudokuai
from competitive_sudoku.sudoku import GameState, Move, TabooMove

from .evaluation import DEFAULT_WEIGHTS
from .game import Position, cells_of
from .mcts import MonteCarloSearch
from .search import AlphaBetaSearch, PASS
from .solver import solve


class SudokuAI(competitive_sudoku.sudokuai.SudokuAI):
    """Sudoku AI that computes a move for a given sudoku configuration."""

    # Settings. The experiment agents in the assignment2 folder are subclasses
    # that only change these values, so all variants share the same code.
    SEARCH = 'hybrid'               # 'alphabeta', 'mcts' or 'hybrid'
    WEIGHTS = DEFAULT_WEIGHTS       # evaluation weights (alpha-beta only)
    ENDGAME_CELLS = 14              # 'hybrid': alpha-beta once this few cells are empty
    CANDIDATES = 6                  # 'hybrid': MCTS chooses among alpha-beta's best cells
    RANK_DEPTH = 3                  # 'hybrid': depth of the alpha-beta ranking
    ALLOW_PASS = True               # may alpha-beta pass on purpose? (see search.py)

    def __init__(self):
        super().__init__()

    def compute_best_move(self, game_state: GameState) -> None:
        board = game_state.board
        player = game_state.current_player
        pos = Position(game_state)
        my_cells = cells_of(pos.reach[player] & pos.empty)
        if not my_cells:
            return                  # nowhere to play (the framework skips us anyway)

        # 1. Safety net.
        fallback = self._any_legal_move(game_state, pos, my_cells)
        if fallback is not None:
            self.propose_move(fallback)

        # 2. One solution of the current board (always exists: the oracle
        #    keeps the puzzle solvable).
        solution = solve(board.squares, board.m, board.n)
        if solution is None:
            return                  # cannot happen in a real game; keep the fallback

        def propose_cell(cell: int) -> None:
            """Propose filling `cell` with its value in our solution."""
            if cell == PASS:
                # The search wants to pass: propose a move the oracle rejects.
                # If there is none, the previously proposed cell simply stays.
                rejected = self._rejected_move(game_state, pos, my_cells, solution)
                if rejected is not None:
                    self.propose_move(rejected)
                return
            square = pos.square(cell)
            self.propose_move(Move(square, solution[board.square2index(square)]))

        propose_cell(my_cells[0])

        # 3. Search for the best cell until the framework stops us.
        alphabeta = AlphaBetaSearch(pos, propose_cell, self.WEIGHTS)
        # MCTS needs to know who is ahead: our score minus the opponent's.
        monte_carlo = MonteCarloSearch(pos, propose_cell,
                                       game_state.scores[player - 1] - game_state.scores[2 - player])
        endgame = pos.empty.bit_count() <= self.ENDGAME_CELLS

        if self.SEARCH == 'mcts':
            monte_carlo.run(player)
        elif self.SEARCH == 'hybrid' and not endgame:
            # Alpha-beta ranks the cells with its territory evaluation: quick,
            # one move deeper each round, proposing its favourite every time.
            for depth in range(1, self.RANK_DEPTH + 1):
                ranked = alphabeta.rank_moves(player, depth)
                propose_cell(ranked[0])
            # MCTS spends the remaining time choosing among the best few.
            monte_carlo.run(player, ranked[:self.CANDIDATES])
        else:
            alphabeta.run(player, self.ALLOW_PASS)

    @staticmethod
    def _legal_moves(game_state: GameState, pos: Position, my_cells: list):
        """Generate the moves on our cells that respect C0 and are not taboo."""
        board = game_state.board
        N = board.N
        for cell in my_cells:
            row, col = pos.square(cell)
            top, left = row - row % board.m, col - col % board.n
            # All values already present in this cell's row, column and block.
            used = {board.get((row, j)) for j in range(N)}
            used |= {board.get((i, col)) for i in range(N)}
            used |= {board.get((i, j)) for i in range(top, top + board.m)
                     for j in range(left, left + board.n)}
            for value in range(1, N + 1):
                move = TabooMove((row, col), value)
                if value not in used and move not in game_state.taboo_moves:
                    yield Move((row, col), value)

    def _any_legal_move(self, game_state: GameState, pos: Position, my_cells: list):
        """Return some legal move (or None); it may still be rejected by the oracle."""
        return next(self._legal_moves(game_state, pos, my_cells), None)

    def _rejected_move(self, game_state: GameState, pos: Position, my_cells: list, solution: list):
        """
        Return a legal move that the oracle is CERTAIN to reject (or None).

        Such a move is how we pass on purpose. It must be a new taboo move:
        proposing a move that is already taboo loses the game. We prove that
        the move makes the puzzle unsolvable with our own solver.
        """
        board = game_state.board
        for move in self._legal_moves(game_state, pos, my_cells):
            k = board.square2index(move.square)
            if move.value != solution[k]:
                values = list(board.squares)
                values[k] = move.value
                if solve(values, board.m, board.n) is None:
                    return move
        return None
