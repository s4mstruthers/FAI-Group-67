# A2 design notes – problem analysis, ideas, agents, experiments

> **Before using this file:** these are working notes produced together with an
> LLM during design and implementation, which the assignment allows. The
> assignment does **not** allow LLM help for writing the report (beyond the
> normal TU/e rules). Treat this as a lab notebook: check the claims, re-run the
> experiments yourselves, and write the report in your own words.

Contents: 1 the problem · 2 six observations about the game · 3 ideas considered ·
4 what was built · 5 the experiment suite · 6 first results · 7 recommendation and open ends

---

## 1. The problem

### 1.1 The game (only the rules that matter for the design)

* Two players take turns writing a value into an empty cell of a sudoku grid
  (normally 9x9, starting empty).
* A cell is **allowed** for a player if it lies in that player's start row
  (top row for player 1, bottom row for player 2) or touches, also diagonally,
  a cell that player filled earlier.
* A move must respect the sudoku rule **C0**: no value twice in a row, column
  or block. Breaking C0, playing a non-allowed cell or repeating a taboo move
  **loses the game immediately**.
* An **oracle** then checks whether the puzzle can still be solved. If not,
  the move is not played, it becomes **taboo**, and the player has simply lost
  the turn.
* Points are only scored for filling the **last empty cell of a region** (row,
  column or block): 1, 3 or 7 points for completing 1, 2 or 3 regions with one move.
* A player without an allowed empty cell is skipped.
* The time per move is unknown to the agent. The agent may propose moves as
  often as it likes; the last proposal counts when the time is up.

### 1.2 What is graded

| Part | Weight | What matters |
|---|---|---|
| Momotor | 25% | Valid moves on **all** board sizes, then 6 games each against greedy, our A1, a "basic" and a "stronger" course agent. Only the number of **wins** counts. Tested on 3x3 boards, 1–10 s per move |
| Report | 50% | Design, experiments with baselines, motivation for the final choice, reflection (incl. LLM use). Peer reviewed |
| Peer review | 25% | Quality of our reviews of other teams |

Consequences for the design: a win by 1 point is worth as much as a win by 40;
the agent must be good at 1 s **and** at 10 s without knowing which it gets;
and it must never forfeit on unusual board sizes.

### 1.3 What went wrong in A1

Our A1 agent runs alpha-beta over every (cell, value) pair that respects C0,
copies the whole game state for every move (`copy.deepcopy`), and judges
positions by the score difference only. Measured on random 3x3 games:

| Cells filled | Legal (cell, value) moves (A1's branching factor) | Playable cells | Legal moves the oracle would reject |
|---|---|---|---|
| 0–9 | 89 | 12 | 0% |
| 10–19 | 96 | 19 | 1% |
| 20–29 | 90 | 22 | 13% |
| 30–39 | 69 | 23 | 41% |
| 40–49 | 45 | 21 | 50% |
| 50–59 | 27 | 17 | 36% |
| 60–69 | 14 | 11 | 19% |
| 70–80 | 5 | 5 | 6% |

(*Branching factor* = number of moves to choose from in a position. A search
that looks d moves ahead visits roughly branching-factor^d positions.)

So the two problems named in the assignment are real and large:

1. With ~90 moves per position A1 cannot look further than 1–2 moves ahead.
2. In the middle game up to half of the moves A1 considers would be rejected.
   A1 lost about 4–5 turns per game this way in our test games.

There is a third problem the assignment does not name: for the first ~60 moves
of a game nobody scores, so "score difference" says nothing about who is
doing well. A1 is effectively playing random moves until the endgame.

---

## 2. Six observations about the game

These drive every design decision below.

**O1 – Values do not matter, cells do.** The oracle keeps the puzzle solvable,
so every empty cell always has at least one value that will be accepted: its
value in any solution of the current board. Points depend only on *which cells*
are filled, and allowed squares only on *who* filled them. If we can compute
one solution, we can forget about values during search. We call the resulting
simplified game the **cell game**: a move is "fill cell x". This is an
*abstraction* (a simplified model of the game that keeps what matters for the
decision). It is exact, not an approximation, as long as nobody plays a
rejected move.

**O2 – A rejected move is a lost turn, and a solver removes them completely.**
Playing a solution value can never be rejected. This fixes problem 2 without
any heuristic.

**O3 – All the points are at the end.** In self-play between two copies of our
agent the score is typically 1–1 after 60 of the 81 moves, and the final 20
moves distribute around 40 points. The very last cell always completes a row,
a column and a block: 7 points. So the game is about **who gets to make the
last moves**.

**O4 – Territory decides who makes the last moves.** Call a cell **private**
to a player if only that player can ever reach it. Reaching means walking
through empty cells, one king's step at a time, from the player's allowed
cells; filled cells block the way. Then:

* When the cells both players can reach are used up, each player can only fill
  private cells. The player with more private cells keeps moving after the
  other is stuck, and collects the regions that are completed last.
* If an unfinished region contains a private cell of ours and none of the
  opponent's, we can keep our cell for last: the region is ours.
* A wall only seals territory if it has no diagonal gaps, because movement is
  also diagonal. A full row of own cells is the simplest wall.

So the opening and middle game are a race for space, comparable to Go or
Tron, and an evaluation function should measure territory.

**O5 – A turn can be passed on purpose.** Proposing a legal move that the
oracle is certain to reject changes nothing on the board and gives the turn to
the opponent. Because the last moves are the valuable ones, changing who moves
when can be worth many points. This is within the rules (a rejected move costs
the turn, nothing else), but each rejected move can be used only once.

**O6 – Time is unknown, so the agent must be "anytime".** It needs a
reasonable proposal after a few milliseconds and should improve it steadily.
Which search method is best turned out to depend on the time available
(section 6), so this matters for the final choice.

---

## 3. Ideas considered

| # | Idea | What it addresses | Verdict |
|---|---|---|---|
| 1 | Human solving rules (naked/hidden singles) to find guaranteed-correct moves | Rejected moves | Not built. Only finds some cells; a full solver covers every cell and is short |
| 2 | **Own sudoku solver**, play only solution values | Rejected moves (O2) | **Built** (`solver.py`, Algorithm X) |
| 3 | **Cell game abstraction** with bitboards | Branching factor (O1), speed | **Built** (`game.py`) |
| 4 | Better alpha-beta: move ordering, transposition table, quiescence search | Search depth | **Built** (`search.py`) |
| 5 | **Territory evaluation** (private cells, sure regions, nearer cells) | No signal before the endgame (O3, O4) | **Built** (`evaluation.py`) |
| 6 | **Monte Carlo tree search** | Avoids hand-made evaluation; sees the real end of the game | **Built** (`mcts.py`) |
| 7 | **Hybrid**: alpha-beta picks a few candidate cells, MCTS chooses among them, alpha-beta solves the endgame exactly | Combines 5 and 6 | **Built** (setting `SEARCH = 'hybrid'`) |
| 8 | **Passing on purpose** when the endgame is solved exactly | O5 | **Built** (small, in `search.py` / `sudokuai.py`) |
| 9 | Random sample of non-guaranteed moves next to the guaranteed ones (suggested in the assignment) | Positions where no guaranteed move is known | Not needed: the solver gives a guaranteed value for every cell |
| 10 | Save/load between turns (reuse the solution, the transposition table or the MCTS tree) | Speed | Not built. Solving takes ~3 ms on 9x9, so there is little to gain; saving costs time and adds failure modes. Re-using the MCTS tree is the most promising variant |
| 11 | Learned evaluation (small neural network, TD-learning) | Better evaluation | Not built. Needs a training pipeline and many self-play games; a slow network in pure Python/NumPy would cost search depth. The three evaluation weights could be tuned by self-play instead |
| 12 | Choosing *values* that make the opponent's moves more likely to be rejected | Opponents without a solver | Not built. Speculative, and useless against strong opponents |
| 13 | Opening book for the first moves | Opening | Not built. The opening depends on what the opponent does |
| 14 | RAVE / all-moves-as-first statistics in MCTS | MCTS needs many playouts | Not built; a candidate if MCTS is developed further |

---

## 4. What was built

### 4.1 Files in `team67_A2/`

| File | Lines of thought |
|---|---|
| `solver.py` | Sudoku as an exact-cover problem, solved with Knuth's Algorithm X (always branch on the most constrained constraint) plus randomised restarts for the rare hard 16x16 case. 9x9 boards take 1–20 ms |
| `game.py` | The cell game. Sets of cells are Python integers used as bit sets ("bitboards"), so playing and undoing a move is a few integer operations instead of a `deepcopy` |
| `evaluation.py` | Territory evaluation: a breadth-first search from both players' allowed cells gives private cells, sure regions and the cells each player reaches first |
| `search.py` | Negamax alpha-beta with iterative deepening, move ordering, a transposition table and quiescence search; optional deliberate pass |
| `mcts.py` | UCT Monte Carlo tree search with a light playout policy (take points, avoid giving regions away) |
| `sudokuai.py` | Entry point; settings that select the search |

Only the Python standard library is used (no NumPy, no save/load).

### 4.2 How a move is chosen

1. **Safety net.** Propose any move that respects C0 and is not taboo. This
   takes well under a millisecond and guarantees we never forfeit for "no move".
2. **Solve** the current board. From here on every proposal uses the solution's value.
3. **Search the cell game** for the best cell, proposing improvements as they are found.

### 4.3 The three searches

* **alphabeta** – iterative deepening alpha-beta with the territory evaluation.
* **mcts** – plain MCTS over all allowed cells.
* **hybrid** – (a) with 14 or fewer empty cells: alpha-beta, which then usually
  searches to the end of the game and plays perfectly; (b) otherwise:
  alpha-beta ranks all cells with a 3-move-deep search, and MCTS spends the
  rest of the time choosing among the 6 best. The idea: alpha-beta's territory
  evaluation is good at discarding bad cells quickly, MCTS is better at
  choosing between good ones when it has time, because its playouts run to the
  real end of the game.

### 4.4 Terms used in the code

* **Negamax** – minimax written from the point of view of the player to move,
  so one function serves both players.
* **Iterative deepening** – search 1 move deep, then 2, then 3, ... and always
  keep the best answer of the last finished depth.
* **Transposition table** – a dictionary that remembers positions already
  searched, because the same position is reached through many move orders.
* **Quiescence search** – at the depth limit, keep searching moves that score
  points, so that a position is never judged while someone is about to score.
* **UCT / UCB1** – the MCTS rule for choosing which move to try next: prefer
  moves with a good average result, plus a bonus for moves tried rarely.
* **Playout** – one fast game played from a position to the end to see who wins.

---

## 5. The experiment suite

### 5.1 Questions

| Experiment | Question | Hypothesis |
|---|---|---|
| **E1 `main`** | Which agent is strongest at 1 s per move? Round robin of alpha-beta, MCTS, hybrid, A1 and greedy | Every A2 variant beats A1 and greedy clearly; the ranking among the variants is open |
| **E2 `time`** | Does the ranking change with 0.5 s or 5 s per move? | MCTS-based agents gain more from extra time than alpha-beta |
| **E3 `ablation`** | What does the territory evaluation add on top of solver + cell game? | Without it the agent still beats A1 (thanks to O1/O2) but loses clearly to the full agent |
| **E4 `boards`** | Does the submitted agent play valid moves on 2x2, 2x3, 3x4 and 4x4 boards? | No forfeits |

### 5.2 Design decisions

* **The real framework plays the games.** `run_experiments.py` starts the
  unchanged `simulate_game.py` for every game and only reads its output. The
  results are therefore produced under the same rules and time control as on Momotor.
* **Balanced starts.** Each pairing plays half its games with either agent
  moving first, so a first-move advantage cannot favour one agent.
* **One line per game** in a CSV file (winner, scores, rejected moves per
  player, how the game ended). All statistics can be recomputed from it, and
  an interrupted run continues where it stopped.
* **Rejected moves are logged** because they explain results (A1 and greedy
  lose turns; A2 should only "lose" turns on purpose).
* **Forfeits are logged separately**: a single forfeit is a bug to fix, not noise.

### 5.3 Statistics (in `analyse_results.py`)

* **Score rate** of A against B = (wins + ½·draws) / games.
* **95% Wilson confidence interval** for the score rate. With few games the
  interval is wide; if it excludes 50% the two agents differ.
* **Exact two-sided sign test.** Null hypothesis: both agents are equally
  strong, so each decided game is a fair coin flip. The p-value is the
  probability of a result at least as one-sided as the observed one under that
  hypothesis. Draws are left out because they do not favour either side.
* **Average score margin**, as a second, more sensitive measure of strength
  (but remember that Momotor only counts wins).

How many games are enough? With 20 games, 15–5 gives p = 0.04 and 14–6 gives
p = 0.12. Small differences between two strong variants therefore need 50–100
games; large differences (A2 against A1) are clear after 10.

### 5.4 Threats to validity (worth discussing in the report)

* **Hardware and parallel games.** Search depth depends on CPU speed. Results
  from a laptop do not transfer exactly to Momotor, and running too many games
  at once slows every agent down.
* **Time per move.** Section 6 shows that the ranking of alpha-beta and MCTS
  flips between 0.3 s and 1 s. Conclusions hold only for the times tested.
* **Opponents.** We can only test against our own agents and greedy; the
  course's "basic" and "stronger" agents are unknown. Beating our own variants
  does not prove strength against a different style of play.
* **Multiple comparisons.** A round robin of 5 agents has 10 pairings; with
  p < 0.05 as threshold, one "significant" result in twenty is expected by chance.
* **Randomness.** All agents break ties randomly, so games differ, but games
  between two deterministic-ish agents can still be correlated.

---
## 6. First results

**Read this caveat first.** The numbers in this section come from a Linux
sandbox with 2 slow CPU cores, where the course's macOS oracle binary cannot
run. A small stand-in oracle with the same rules was used instead, including a
re-implementation of the greedy player's move choice. The agents' own code is
identical. These results were used to make design decisions and to check that
the suite works; **they are not results for the report.** Re-run the suite on
your own machine with the real oracle (section 5 and `README.md`).

### 6.1 Development matches

Played with an in-process test harness (same rules, time limit enforced with a
timer, starting player alternated). W–D–L is from the first agent's point of
view; "margin" is its average points difference per game.

| Match | Time per move | Games | W–D–L | Margin | Sign test p |
|---|---|---|---|---|---|
| alpha-beta vs greedy | 0.1 s | 10 | 10–0–0 | +37.1 | 0.002 |
| alpha-beta vs A1 | 0.1 s | 6 | 6–0–0 | +42.2 | 0.031 |
| MCTS vs greedy | 0.1 s | 10 | 10–0–0 | +24.1 | 0.002 |
| alpha-beta vs MCTS | 0.1 s | 20 | 20–0–0 | +29.4 | <0.001 |
| alpha-beta vs MCTS | 0.4 s | 12 | 7–0–5 | +15.9 | 0.774 |
| alpha-beta vs MCTS | 1.0 s | 10 | 2–0–8 | −4.5 | 0.109 |
| **hybrid vs MCTS** | 0.3 s | 16 | 16–0–0 | +28.9 | <0.001 |
| **hybrid vs alpha-beta** | 0.3 s | 16 | 8–0–8 | −4.8 | 1.000 |
| **hybrid vs MCTS** | 1.0 s | 10 | 9–0–1 | +24.7 | 0.021 |
| **hybrid vs alpha-beta** | 1.0 s | 10 | 9–0–1 | +12.6 | 0.021 |
| alpha-beta, points-only evaluation vs alpha-beta | 0.1 s | 20 | 0–0–20 | −29.4 | <0.001 |
| alpha-beta without the "nearer cells" term vs alpha-beta | 0.1 s | 20 | 0–0–20 | −23.4 | <0.001 |

What these matches suggest:

1. **Solver + cell game is the big step.** Every A2 variant wins every game
   against A1 and greedy, with zero rejected moves of its own, while A1 and
   greedy lose 4–10 turns per game to rejected moves.
2. **The territory evaluation is essential for alpha-beta.** With a points-only
   evaluation (as in A1) the same search loses 0–20 to the full version. Of
   the three terms, "nearer cells" matters most: before any wall is closed it
   is the only signal the search has.
3. **Alpha-beta and MCTS swap places as time grows.** Alpha-beta wins 20–0 at
   0.1 s and loses 2–8 at 1 s. A plausible explanation: extra time buys
   alpha-beta only one or two more moves of depth while its evaluation stays
   the same, whereas MCTS turns extra time directly into more playouts, and
   playouts see the real end of the game (O3).
4. **The hybrid is at least as good as either at both speeds.** It ties
   alpha-beta at 0.3 s and beats both alpha-beta and MCTS 9–1 at 1 s. Letting
   alpha-beta shortlist 6 cells means MCTS spends its playouts on about a
   quarter of the moves, and never on a move that is positionally bad.

Things that were tried and made no measurable difference (20–24 games each,
all within noise): doubling or halving the region and private-cell weights;
tripling the nearer-cells weight; an extra term that awards contested regions
to the player with more private cells (removed again to keep the code small).
An earlier hybrid that only switched from MCTS to alpha-beta in the endgame was
no better than plain MCTS (7–9) and was replaced by the current one.

### 6.2 Trial run of the experiment suite

The same pipeline you will use (`run_experiments.py` → CSV →
`analyse_results.py`), with only 2 games per pairing to keep it short. The raw
files are `experiments/results/trial_sandbox.csv` and `.md`.

All games at 1.0 s per move on the empty 3x3 board, 2 games per pairing
(one with each agent starting). "Rejected" = moves rejected by the oracle per game.

| A | B | A wins | B wins | Avg margin for A | Rejected A / B |
|---|---|---|---|---|---|
| alpha-beta | MCTS | 0 | 2 | −20.0 | 0.0 / 0.0 |
| alpha-beta | hybrid | 0 | 2 | −16.5 | 0.0 / 0.0 |
| alpha-beta | A1 | 2 | 0 | +38.0 | 0.0 / 5.0 |
| alpha-beta | greedy | 2 | 0 | +38.0 | 0.0 / 10.5 |
| MCTS | hybrid | 1 | 1 | −7.0 | 0.0 / 0.5 |
| MCTS | A1 | 2 | 0 | +30.0 | 0.0 / 7.0 |
| MCTS | greedy | 2 | 0 | +32.5 | 0.0 / 5.0 |
| hybrid | A1 | 2 | 0 | +34.5 | 0.0 / 3.0 |
| hybrid | greedy | 2 | 0 | +34.5 | 0.0 / 3.0 |
| A1 | greedy | 1 | 1 | +8.5 | 12.0 / 14.0 |
| points-only alpha-beta | A1 | 2 | 0 | +25.0 | 0.0 / 9.5 |
| alpha-beta | points-only alpha-beta | 2 | 0 | +32.5 | 0.0 / 0.0 |
| submitted agent | same without pass | 2 | 0 | +12.5 | 0.5 / 0.0 |

No game ended in a forfeit. The only rejected moves by an A2 variant are the
hybrid's deliberate passes.

With 2 games per pairing no single row means anything statistically; the
point is that the suite runs end to end and that the direction of every result
agrees with section 6.1.

---

## 7. Recommendation and open ends

**Submit the hybrid** (it is the default in `team67_A2/sudokuai.py`). Reasons:

* Momotor plays at 1–10 s per move, the range where the hybrid was clearly
  the strongest variant, and it does not fall behind at shorter times.
* It inherits the properties that matter for correctness: a legal proposal
  within the first millisecond, no rejected moves, valid moves on every board
  size tested (2x2, 2x3, 3x3, 3x4, 4x4) and in the `rows`, `border` and
  `random` play modes.

Before relying on this, confirm it with the real oracle: run `main` (and
ideally `time`) and check that the hybrid's rows hold up. If your machine is
much faster than the sandbox, the point where MCTS overtakes alpha-beta will
move to shorter times, which should favour the hybrid even more.

Open ends, roughly in order of expected value:

1. **Tune the hybrid's settings** with the suite: `CANDIDATES` (6), `RANK_DEPTH`
   (3), `ENDGAME_CELLS` (14) in `sudokuai.py`, and `EXPLORATION` (0.7) in
   `mcts.py`. None of these were tuned; they are first guesses. Add an
   experiment agent per value (a 5-line file in `agents/`) and compare with
   50+ games per pairing.
2. **Longer thinking times.** Nothing was tested above 1 s. The `time`
   experiment covers 5 s.
3. **Is the deliberate pass worth keeping?** In development games it was used
   about 0.2 times per game. The `ablation` experiment measures its effect; if
   there is none, setting `ALLOW_PASS = False` removes a feature that needs
   explaining.
4. **Re-use the MCTS tree between turns** with the save/load functions.
5. **A stronger opponent to test against.** All evidence is against our own
   agents and greedy. An agent written independently by a teammate, or an
   exchange of agents with another team if the course allows it, would be a
   better test.

Submission checklist:

* The zip must contain `team67_A2/` **and** the unchanged `team67_A1/`.
  `make_submission.py` currently packs one folder, so it needs a small
  extension (or two runs and a manual merge).
* The grading server runs Python 3.10.9. The code uses `int.bit_count()`,
  which exists from Python 3.10 on, and nothing newer.
* `team67_A2/` does not import anything from `assignment2/`, so it is
  self-contained as required. The experiment agents import `team67_A2`, not
  the other way round.
