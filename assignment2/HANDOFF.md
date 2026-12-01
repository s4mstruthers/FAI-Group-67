# Handoff note – Assignment 2 (team 67, competitive sudoku)

Written 30 Nov 2026 at the end of a design/build session in a cloud sandbox.
Purpose: let a new session (Claude Code on Sam's Mac) continue without
re-deriving anything. Read `ANALYSIS.md` for the reasoning behind the design.

## 1. Where things stand

| Item | State |
|---|---|
| `team67_A2/` (agent to submit) | Written, runs, default search is `hybrid` |
| `assignment2/agents/` (5 experiment variants) | Written, each is a 5–10 line subclass of `team67_A2` |
| `assignment2/experiments/` (runner + statistics) | Written, ran end to end in the sandbox |
| `assignment2/ANALYSIS.md`, `README.md` | Written |
| Real oracle check and smoke test | Done on Sam's Mac, 30 Nov 2026 – see section 2 |
| All experiments against the real oracle (`main`, `boards`, `time`, `long`, `ablation`, `tune`) | Done 30 Nov 2026 – see section 4 |
| `A2_explainer_methods_and_results.pdf` | Written 30 Nov 2026. LLM-assisted explainer of the methods and results for the team; not report text |
| Git | Nothing committed. All of the above is untracked |

The repository also had nine deleted `team67_A1-*-match-result.txt` files as
uncommitted changes before this work started. They are not part of it.

## 2. Real oracle check and smoke test (done 30 Nov 2026)

`bin/solve_sudoku` is a macOS x86-64 binary and could not run in the Linux
sandbox. Everything there was tested with a stand-in oracle written for the
sandbox (same rules, own re-implementation of the greedy player's move
choice). The stand-in is not in the repo. The four commands below were then
run on Sam's Mac (arm64, binary runs under Rosetta; `faint`, Python 3.10.9):

```
python simulate_game.py --check
python simulate_game.py --first=team67_A2 --second=greedy_player --board=boards/empty-3x3.txt --time=1
python assignment2/experiments/run_experiments.py smoke
python assignment2/experiments/analyse_results.py
```

Results:

* `--check`: "The sudoku_solve program works."
* 3x3 game at 1 s: `team67_A2` beat `greedy_player` 43–3. `team67_A2` had no
  rejected moves; all four "The sudoku has no solution after the move" lines
  were greedy's. No errors, no forfeit.
* `smoke` (2x2, 0.5 s, 2 games): `team67_A2` won 15–3 as first player and
  14–4 as second, both ended by score. The rows are in
  `experiments/results/results.csv`.
* The runner's parsing holds on real output. The smoke games had no rejected
  moves, so `parse_game_output` was also run on the log of the 3x3 game above:
  it gave first wins, 43–3, rejected 0 / 4, ended by score.

Still open after this check:

* The numbers in `ANALYSIS.md` section 6 and in
  `experiments/results/trial_sandbox.*` are still the sandbox ones.
  `ANALYSIS.md` has not been updated with the real-oracle results in
  section 4 below.
* `team67_A2` made no deliberate pass in these three games. Later games did
  show rejected moves that look like deliberate passes (section 4.2), but no
  log has been checked move by move to confirm that they were.

## 3. Design in five lines

1. `solver.py` finds one full solution of the current board (Algorithm X).
   Playing a cell's solution value can never be rejected by the oracle.
2. `game.py` models the game as "which cell do I fill" (values dropped), on
   bitboards with play/undo.
3. `evaluation.py` judges a position by territory (private cells, sure
   regions, cells reached first), because points only appear at the end.
4. `search.py` is alpha-beta (iterative deepening, move ordering,
   transposition table, quiescence). `mcts.py` is UCT with a light playout policy.
5. `sudokuai.py`, `SEARCH = 'hybrid'`: alpha-beta ranks all cells at depth 3,
   MCTS chooses among the best 6; with 14 or fewer empty cells alpha-beta alone
   searches to the end and may pass on purpose (propose a provably rejected move).

## 4. Results so far

### 4.1 Sandbox (stand-in oracle, provisional)

* Every A2 variant won every game against `team67_A1` and `greedy_player`.
* alpha-beta beat MCTS 20–0 at 0.1 s per move and lost 2–8 at 1 s.
* hybrid beat alpha-beta 9–1 and MCTS 9–1 at 1 s; tied alpha-beta 8–8 at 0.3 s.
* alpha-beta with a points-only evaluation lost 0–20 to the full version.
* Nothing was tested above 1 s per move. Momotor uses 1–10 s.

### 4.2 Real oracle, Sam's Mac, 30 Nov 2026

Raw data: `experiments/results/results.csv` (538 games: 2 smoke, 200 main,
16 boards, 50 time, 50 long, 60 ablation, 160 tune; all ended on score);
tables:
`experiments/results/results.md`. Run with `--workers 4` on a Mac with
4 performance and 6 efficiency cores.

**`main`** – 1 s per move, empty 3x3, 20 games per pairing, each agent
starting half of them. All 200 games ended on score; no forfeits, no crashes.
Games took 83–117 s (89 s on average).

| A | B | A wins | Draws | B wins | Avg margin for A | Rejected per game, A / B |
|---|---|---|---|---|---|---|
| hybrid | alpha-beta | 19 | 0 | 1 | +14.7 | 0.1 / 0.2 |
| hybrid | MCTS | 18 | 0 | 2 | +23.6 | 0.3 / 0.0 |
| MCTS | alpha-beta | 18 | 0 | 2 | +9.2 | 0.0 / 0.0 |
| hybrid | A1 | 20 | 0 | 0 | +37.5 | 0.0 / 5.9 |
| hybrid | greedy | 20 | 0 | 0 | +38.4 | 0.0 / 4.8 |
| alpha-beta | A1 | 20 | 0 | 0 | +39.3 | 0.0 / 6.4 |
| alpha-beta | greedy | 20 | 0 | 0 | +38.2 | 0.0 / 6.7 |
| MCTS | A1 | 20 | 0 | 0 | +31.3 | 0.0 / 8.0 |
| MCTS | greedy | 20 | 0 | 0 | +34.1 | 0.0 / 6.0 |
| A1 | greedy | 8 | 1 | 11 | +1.9 | 11.3 / 10.2 |

* Same ranking as in the sandbox: hybrid > MCTS > alpha-beta, and every A2
  variant beats A1 and greedy every time. Sign test p < 0.001 for every
  pairing except A1 vs greedy (p = 0.65).
* MCTS beat alpha-beta 18–2 here, against 8–2 in the sandbox.
* A2 variants had rejected moves in 8 games, only the hybrid and alpha-beta
  (both have `ALLOW_PASS = True`), never MCTS. This fits deliberate passes,
  but the runner keeps no game logs, so it was not confirmed per move.

**`boards`** – `team67_A2` vs greedy, 1 s per move, 4 games per board, 2 with
each agent starting. `team67_A2` won all 16 on score, with no forfeits and no
rejected moves of its own. No game hung.

| Board | A2 wins | Avg margin | Rejected per game, A2 / greedy | Game length |
|---|---|---|---|---|
| 2x2 | 4 of 4 | +13.2 | 0.0 / 0.0 | 17 s |
| 2x3 | 4 of 4 | +22.5 | 0.0 / 2.8 | 37–42 s |
| 3x4 | 4 of 4 | +44.0 | 0.0 / 4.8 | 149–156 s |
| 4x4 | 4 of 4 | +59.8 | 0.0 / 14.8 | 270–283 s |

* **Two 2x2 games were replayed.** In the first `boards` run both 2x2 games
  with greedy moving first ended 0–0 after 1 second with a forfeit by
  **greedy** on its first move. Those two rows were removed from
  `results.csv` and the games played again (15–3 and 16–2 for `team67_A2`).
  The report should mention this.
* The forfeit was not reproduced in 15 replays with the runner's launch
  method, nor in the 2 replacement games. Cause not confirmed. A guess:
  greedy calls `bin/solve_sudoku` itself for its move, and a cold start of
  that binary under Rosetta, with four games starting at once, used up its
  1 second.
* In four of those 15 replays `team67_A2` had one rejected move, each with 9
  or fewer cells empty, and won the game. This fits a deliberate pass.

**`time` and `long`** – the time experiment: `time` at 0.5 s per move and
`long` at 5 s, empty 3x3, 10 games per pairing, each agent starting half of
them. The 1 s column repeats `main` (20 games). All 100 games ended on
score; no forfeits. Cells are wins of A – wins of B.

| A | B | 0.5 s | 1 s | 5 s |
|---|---|---|---|---|
| hybrid | alpha-beta | 8–2 | 19–1 | 10–0 |
| hybrid | MCTS | 9–1 | 18–2 | 10–0 |
| MCTS | alpha-beta | 9–0 (1 draw) | 18–2 | 10–0 |
| `team67_A2` | A1 | 10–0 | 20–0 | 10–0 |
| `team67_A2` | greedy | 10–0 | 20–0 | 10–0 |

* The order hybrid > MCTS > alpha-beta holds at all three times, and the
  hybrid's lead grows with time. 8–2 on its own has p = 0.11; every 10–0 has
  p = 0.002.
* More time does not help A1: against `team67_A2` it averaged 4.1 points at
  0.5 s, 4.3 at 1 s and 3.3 at 5 s, with about 6 rejected moves per game at
  every time. Average margins for `team67_A2`: +36.8, +37.5, +39.8 against
  A1 and +36.6, +38.4, +41.9 against greedy.
* Unlike in the sandbox (alpha-beta ahead of MCTS at 0.1 s, hybrid level with
  alpha-beta at 0.3 s), MCTS was ahead of alpha-beta already at 0.5 s here.
  Nothing below 0.5 s was tested with the real oracle.
* Other work shared the machine during the first 20 `long` games (hybrid
  against MCTS and alpha-beta): profiling and 8 extra games against greedy.
  Both sides of a game were affected alike.

**`ablation`** – 1 s per move, empty 3x3, 20 games per pairing, each agent
starting half of them. All 60 games ended on score; no forfeits.

| A | B | A wins | B wins | Avg margin for A | Rejected per game, A / B | Sign test p |
|---|---|---|---|---|---|---|
| alpha-beta, points only (`a2_material`) | A1 | 20 | 0 | +24.8 | 0.0 / 9.4 | < 0.001 |
| alpha-beta | alpha-beta, points only | 20 | 0 | +29.3 | 0.0 / 0.0 | < 0.001 |
| `team67_A2` | same without pass (`a2_nopass`) | 17 | 3 | +9.1 | 0.4 / 0.0 | 0.003 |

* Solver + cell game alone, with A1's own points-only evaluation, beat A1 in
  every game. The territory evaluation is a second clear step on top.
* **The deliberate pass helps: keep `ALLOW_PASS = True`.** As second player
  `team67_A2` passed exactly once in 8 of its 10 games and won all 8; it
  lost the 2 games in which it did not pass. As first player it won 9 of 10
  and never passed. `a2_nopass` cannot pass back, so against an opponent
  that can, the gain is probably smaller.

**Two games at 10 s per move** (not in `results.csv`): `team67_A2` beat
greedy 45–4 as first player and beat `a2_mcts` 26–13 as second player. Both
ended on score with no errors. Peak memory of the largest process, as
reported by `/usr/bin/time -l`, was 94 MB and 137 MB. This only shows that
nothing breaks at 10 s; two games say nothing about strength.

**`tune`** – screening of the hybrid's untuned settings. 1 s per move, empty
3x3. Each variant changes ONE setting by a large step and played 20 games
against the unchanged hybrid (new experiment `tune`, eight new folders in
`agents/`). All 160 games ended on score; no forfeits.

| Variant (hybrid has) | Variant wins | Hybrid wins | Avg margin for variant | Sign test p |
|---|---|---|---|---|
| `CANDIDATES` 3 (6) | 11 | 9 | +0.4 | 0.82 |
| `CANDIDATES` 12 (6) | 11 | 9 | +0.5 | 0.82 |
| `RANK_DEPTH` 2 (3) | 10 | 10 | −0.8 | 1.00 |
| `RANK_DEPTH` 4 (3) | 10 | 10 | −0.5 | 1.00 |
| `ENDGAME_CELLS` 10 (14) | 12 | 8 | −0.5 | 0.50 |
| `ENDGAME_CELLS` 18 (14) | 7 | 13 | −4.1 | 0.26 |
| `EXPLORATION` 0.35 (0.7) | 6 | 14 | −3.0 | 0.12 |
| `EXPLORATION` 1.4 (0.7) | 8 | 12 | −2.6 | 0.50 |

* No variant differs measurably from the current settings, so
  **`team67_A2` was left unchanged**. Halving or doubling a setting moves the
  result by less than 20 games can show; the two largest shifts
  (`EXPLORATION` 0.35 and `ENDGAME_CELLS` 18) are both for the worse.
* 20 games only show large differences (15–5 is needed for p = 0.04). A
  setting that is 55% better would not be found this way; finding it would
  take several hundred games per comparison.
* Rejected moves are common when two hybrids meet: 79 of the 160 games had at
  least one, 0.2–0.8 per player per game. In `main` they were rare.

**Other checks on 30 Nov 2026** (real oracle, not in `results.csv`):

* `team67_A2` vs greedy at 1 s, one game with each agent starting: 3x3 in
  `border` mode, 3x3 in `random` mode, and the pre-filled `board-2x2.txt` and
  `board-2x3.txt` (which start with taboo moves). `team67_A2` won all 8 on
  score, no errors.
* Timings on 3x3 positions from three quick self-play games, measured on
  the idle machine: ranking all cells 3 moves deep takes about 0.02 s
  (median; 0.4 s in the slowest of 21 positions); MCTS does about 5 000
  playouts per second early and 22 000 late in the game; the exact endgame
  search (including the pass check) takes 0.3–0.5 s at 14 empty cells,
  1.4–2.0 s at 16, 7–10 s at 18 and more than 10 s at 20. So at 14 the exact
  search fits a 1 s move on this Mac, with little margin on slower hardware;
  if it does not finish, the agent plays alpha-beta's best move so far.
* Search depth within 1 s on two example positions (23 and 47 cells filled):
  A1 completes 2 and 3 moves of look-ahead with 112 and 44 choices per turn;
  A2's alpha-beta completes 5 and 7 with 30 and 23 choices.
* Code read-through of `team67_A2/`: no defects found. The solver is
  complete (the node budget only triggers a restart), so "unsolvable" from
  it is a proof, which the deliberate pass relies on.

Not tested with the real oracle: matches above 5 s per move (Momotor goes
up to 10 s), beyond the two single games above; anything below 0.5 s; and
any opponent other than greedy, A1 and our own variants.

## 5. Next steps, in order

1. ~~Section 2 above (real oracle, smoke test).~~ Done 30 Nov 2026.
2. ~~Run the experiments.~~ All done 30 Nov 2026 (section 4.2). The time
   experiment is split in `run_experiments.py`: `time` plays its five
   pairings at 0.5 s (about 10 min with 4 workers) and `long` plays the same
   five pairings at 5 s (about 95 min). To add games, pass a larger
   `--games`; re-running a command plays only the games that are missing.
3. A first screening of these settings found nothing to change (`tune`,
   section 4.2); `FIRST_REPORT` and `DEFAULT_WEIGHTS` were not screened.
   Further tuning is only worth it with far more games. Original step:
   Tune the untuned settings, one at a time, 50+ games per comparison:
   `CANDIDATES` (6), `RANK_DEPTH` (3), `ENDGAME_CELLS` (14) in
   `team67_A2/sudokuai.py`; `EXPLORATION` (0.7), `FIRST_REPORT` (200) in
   `team67_A2/mcts.py`; `DEFAULT_WEIGHTS` in `team67_A2/evaluation.py`.
   To test a value, add an agent folder in `assignment2/agents/` (copy
   `a2_nopass`) and a pairing in `EXPERIMENTS` in `run_experiments.py`.
4. ~~Decide from the `ablation` results whether the deliberate pass stays
   (`ALLOW_PASS`).~~ Decided 30 Nov 2026: it stays (17–3, section 4.2).
5. ~~Extend `make_submission.py`: the A2 zip must contain `team67_A2/` and the
   unchanged `team67_A1/`; the script currently packs one folder.~~ Done
   30 Nov 2026. Build the zip with
   `python make_submission.py team67_A2 --also team67_A1`: it plays one test
   game per folder and writes `team67_A2.zip` with both folders at the top
   level. Checked: the zip holds 11 `.py` files and nothing else, both folders
   are identical to the repository, `team67_A1/` is unchanged since commit
   `47248b0`, and a game `team67_A2` against `team67_A1` played from the
   unpacked zip ran normally (43–6). The zip is not in git (`*.zip` is
   ignored): rebuild it before uploading. Whether the zip has to carry the A1
   folder was taken from `ANALYSIS.md`, not re-read in the assignment text.
6. Ideas not built: re-using the MCTS tree between turns via save/load; RAVE.

## 6. Rules that must keep holding

* Do not edit `competitive_sudoku/`, `simulate_game.py`, `play_match.py`, the
  `*_player/` folders, `boards/` or `team67_A1/`.
* `team67_A2/` must be self-contained: relative imports only, nothing from
  `assignment2/`, never call `bin/solve_sudoku`, single-threaded.
* Python 3.10.9 on the grading server. The code uses `int.bit_count()`
  (3.10+) and nothing newer. Standard library only so far.
* The agent must return valid moves on any board size. Checked in the sandbox
  on 2x2, 2x3, 3x3, 3x4, 4x4 in `rows` mode, and 2x2/2x3 in `border`/`random`.
* Deadline for Momotor and report: Wed 6 Jan 2027, 23:59.
* The report may not be written with LLM help (beyond normal TU/e rules).
  `ANALYSIS.md` and this file are LLM-assisted working notes, not report text.
* Team preference: code as simple as possible, no unnecessary libraries,
  thorough comments.

## 7. Things that will otherwise cost time

* `simulate_game.py` takes `--first=` / `--second=`; `play_match.py` takes the
  two players as positional arguments. The root `README.md` shows
  `play_match.py --first=...`, which does not match `play_match.py`.
* `--playmode=classic` crashes inside the framework's own board printer
  (`occupied_squares1` is `None`), independent of the agent. The agent itself
  handles a classic game state.
* On macOS, plain `simulate_game.py` starts a new Python interpreter for every
  move (spawn), which eats thinking time. `play_match.py` and
  `run_experiments.py` switch to `fork`. Compare agents with those, not with
  hand-run `simulate_game.py` games at short times.
* `run_experiments.py` runs each game in a temporary directory with a copy of
  `bin/`, so parallel games cannot mix up save/load pickle files. It has no
  per-game timeout: a game that hangs blocks the run.
* The runner does not keep game logs, only the CSV row. After a run, check
  the `ended_by` column for `forfeit` and see who forfeited: a forfeit by the
  opponent is counted as a win (see the greedy forfeits in section 4.2).
  To drop a row and replay it, delete the line from `results.csv` and re-run
  the same experiment.
* The runner reads the non-quiet output of `simulate_game.py`; lines it relies
  on: `Calculate a move for player N`, `The sudoku has no solution after the
  move`, `Score: a - b`, `... wins the game`, `The game ends in a draw`.
* Experiment agents are addressed by dotted module name, e.g.
  `--first=assignment2.agents.a2_mcts`.
* The solver uses randomised restarts; on 9x9 it takes 1–20 ms, on 16x16
  occasionally over a second. The agent always proposes a legal fallback move
  before solving.
