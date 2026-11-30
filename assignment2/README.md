# Assignment 2 – team 67

Everything for A2 that is not the submitted agent itself lives in this folder.
The course framework (`competitive_sudoku/`, `simulate_game.py`, `play_match.py`,
the `*_player/` folders, `boards/`) and `team67_A1/` are untouched.

| Path | What it is |
|---|---|
| `../team67_A2/` | **The agent we submit.** Must sit in the repository root, next to `simulate_game.py` |
| `ANALYSIS.md` | Design notes: problem analysis, ideas considered, the agents, the experiment plan, first results |
| `HANDOFF.md` | Where things stand, the real-oracle results so far, and next steps |
| `A2_explainer_methods_and_results.pdf` | Illustrated explainer of every method tried and the results, for the team. LLM-assisted: not report text |
| `agents/` | Experiment agents: tiny subclasses of `team67_A2` that only change a setting |
| `experiments/run_experiments.py` | Plays the matches (through the unchanged `simulate_game.py`) and logs every game to CSV |
| `experiments/analyse_results.py` | Turns the CSV into tables with confidence intervals and significance tests |
| `experiments/results/` | Output of the two scripts |

## The agents

| Module name (for `--first` / `--second`) | Agent |
|---|---|
| `team67_A2` | Submitted agent (currently identical to `a2_hybrid`) |
| `assignment2.agents.a2_alphabeta` | Solver + cell game + alpha-beta with territory evaluation |
| `assignment2.agents.a2_mcts` | Solver + cell game + Monte Carlo tree search |
| `assignment2.agents.a2_hybrid` | Alpha-beta shortlists 6 cells, MCTS chooses among them; alpha-beta alone in the endgame |
| `assignment2.agents.a2_material` | Ablation: alpha-beta that only counts points (no territory evaluation) |
| `assignment2.agents.a2_nopass` | Ablation: submitted agent without the deliberate pass |
| `assignment2.agents.a2_cand3`, `a2_cand12` | Tuning: hybrid with 3 or 12 shortlisted cells instead of 6 |
| `assignment2.agents.a2_rank2`, `a2_rank4` | Tuning: hybrid whose alpha-beta ranking is 2 or 4 moves deep instead of 3 |
| `assignment2.agents.a2_end10`, `a2_end18` | Tuning: hybrid whose endgame starts at 10 or 18 empty cells instead of 14 |
| `assignment2.agents.a2_explore035`, `a2_explore140` | Tuning: hybrid with MCTS exploration constant 0.35 or 1.4 instead of 0.7 |
| `team67_A1` | Our unchanged A1 agent (baseline) |
| `greedy_player` | Course baseline |

All A2 variants share the code in `team67_A2/`; which search runs is a setting
at the top of `team67_A2/sudokuai.py`. To submit a different variant, change
`SEARCH` there.

## Running things

All commands are run from the repository root with the `faint` environment active.

```
# One game to watch
python simulate_game.py --first=team67_A2 --second=greedy_player --board=boards/empty-3x3.txt --time=1

# Experiments
python assignment2/experiments/run_experiments.py --list             # what is available
python assignment2/experiments/run_experiments.py smoke              # 2-minute check that the setup works
python assignment2/experiments/run_experiments.py main --workers 4   # E1: round robin
python assignment2/experiments/run_experiments.py time --workers 4   # E2: 0.5 s per move
python assignment2/experiments/run_experiments.py ablation --workers 4   # E3
python assignment2/experiments/run_experiments.py boards --workers 4     # E4: other board sizes
python assignment2/experiments/run_experiments.py long --workers 4       # E2b: the same pairings at 5 s per move
python assignment2/experiments/run_experiments.py tune --workers 4       # E5: screening of the hybrid's settings
python assignment2/experiments/analyse_results.py                    # tables + statistics
```

A game on the 3x3 board takes about 85 moves, so roughly 1.5 minutes at 1 s per
move and 7 minutes at 5 s per move. Runs can be interrupted and continued: a
re-run only plays the games that are not in the CSV yet. `--games N` changes
the number of games per pairing.

`--workers N` plays N games at once. Keep N below the number of CPU cores,
otherwise the agents get less thinking time than in a real game.

To start an experiment from scratch, delete `experiments/results/results.csv`
(or pass `--output another.csv`).
