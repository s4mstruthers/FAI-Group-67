#!/usr/bin/env python3
"""
Experiment runner for Assignment 2: plays many games and logs each one to CSV.

Every game is played by the UNCHANGED course script simulate_game.py, started
as a separate process, so the games follow exactly the rules and time control
that Momotor uses. This script only decides which games to play, reads the
text that simulate_game.py prints, and appends one line per game to a CSV
file. analyse_results.py turns that file into tables and statistical tests.

Usage (from the repository root, with the 'faint' environment active):

  python assignment2/experiments/run_experiments.py --list
  python assignment2/experiments/run_experiments.py smoke
  python assignment2/experiments/run_experiments.py main --workers 4
  python assignment2/experiments/run_experiments.py main --games 40 --workers 4

Useful to know:
  * Interrupting is safe (Ctrl+C). Finished games are already in the CSV and
    a re-run of the same command only plays the games that are still missing.
  * Each pairing plays half of its games with either agent moving first,
    because the starting player has an advantage.
  * --workers N plays N games at the same time. A game keeps one CPU core
    busy, so stay below your number of cores: when agents have to share a
    core they search less deep and the results no longer reflect a real game.
"""

import argparse
import csv
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]            # the repository root
RESULTS_DIR = Path(__file__).resolve().parent / 'results'

# Short names for the agents that take part in the experiments.
A2 = 'team67_A2'                                      # the agent we submit
A1 = 'team67_A1'                                      # last assignment's agent (baseline)
GREEDY = 'greedy_player'                              # course baseline
ALPHABETA = 'assignment2.agents.a2_alphabeta'         # variants of A2, see assignment2/agents
MCTS = 'assignment2.agents.a2_mcts'
HYBRID = 'assignment2.agents.a2_hybrid'
MATERIAL = 'assignment2.agents.a2_material'
NOPASS = 'assignment2.agents.a2_nopass'


def round_robin(agents):
    """All pairings in which every agent meets every other agent once."""
    return list(combinations(agents, 2))


# The experiments. Each one is a list of pairings that is played on every
# listed board with every listed time per move. `games` is the number of
# games PER PAIRING, per board, per time (can be overridden with --games).
EXPERIMENTS = {
    # Quick check that everything runs (about 2 minutes).
    'smoke': dict(pairings=[(A2, GREEDY)], boards=['empty-2x2'], times=[0.5], games=2),

    # E1 - Which agent is the strongest? Round robin of all candidates and baselines.
    'main': dict(pairings=round_robin([ALPHABETA, MCTS, HYBRID, A1, GREEDY]),
                 boards=['empty-3x3'], times=[1.0], games=20),

    # E2 - Does the ranking depend on the thinking time? 'time' plays at 0.5 s
    #      and 'long' (below) the same pairings at 5 s; 1.0 s is covered by 'main'.
    'time': dict(pairings=round_robin([ALPHABETA, MCTS, HYBRID]) + [(A2, A1), (A2, GREEDY)],
                 boards=['empty-3x3'], times=[0.5], games=10),

    # E2b - The pairings of 'time' at 5 s per move. A 5 s game takes about 7.5
    #       minutes, so this is the slow one. The first two pairings (the
    #       submitted search against the other two) answer the main question.
    'long': dict(pairings=[(HYBRID, MCTS), (HYBRID, ALPHABETA), (ALPHABETA, MCTS),
                           (A2, A1), (A2, GREEDY)],
                 boards=['empty-3x3'], times=[5.0], games=10),

    # E5 - Screening of the hybrid's settings: every variant changes ONE setting
    #      by a large step and plays the unchanged hybrid. 20 games only show
    #      large differences (15-5 gives p = 0.04); confirm anything promising
    #      with more games before adopting it.
    'tune': dict(pairings=[('assignment2.agents.a2_' + variant, HYBRID) for variant in
                           ['cand3', 'cand12', 'rank2', 'rank4', 'end10', 'end18',
                            'explore035', 'explore140']],
                 boards=['empty-3x3'], times=[1.0], games=20),

    # E3 - Which parts of the design matter?
    #      MATERIAL vs A1:        solver + cell game alone (same evaluation as A1)
    #      ALPHABETA vs MATERIAL: what the territory evaluation adds
    #      A2 vs NOPASS:          what passing on purpose adds
    'ablation': dict(pairings=[(MATERIAL, A1), (ALPHABETA, MATERIAL), (A2, NOPASS)],
                     boards=['empty-3x3'], times=[1.0], games=20),

    # E4 - Does the submitted agent play valid moves on every board size?
    'boards': dict(pairings=[(A2, GREEDY)],
                   boards=['empty-2x2', 'empty-2x3', 'empty-3x4', 'empty-4x4'],
                   times=[1.0], games=4),
}

# Starts simulate_game.py's main() the way play_match.py does: with the 'fork'
# start method where it exists (macOS, Linux). Without it, Python starts a
# fresh interpreter for every single move, which eats into the thinking time.
LAUNCHER = ("import multiprocessing, simulate_game\n"
            "if 'fork' in multiprocessing.get_all_start_methods():\n"
            "    multiprocessing.set_start_method('fork')\n"
            "simulate_game.main()")

CSV_COLUMNS = ['experiment', 'board', 'time', 'first', 'second', 'winner',
               'score_first', 'score_second', 'taboo_first', 'taboo_second',
               'ended_by', 'seconds']


def play_game(first: str, second: str, board: str, seconds_per_move: float) -> dict:
    """
    Play one game with simulate_game.py and return what happened.

    The game runs in its own temporary working directory (with a copy of the
    oracle in bin/), so that games played at the same time can never mix up
    files such as the save/load pickles, which are stored in the working
    directory.
    """
    started = time.time()
    with tempfile.TemporaryDirectory() as workdir:
        shutil.copytree(ROOT / 'bin', Path(workdir) / 'bin')
        command = [sys.executable, '-c', LAUNCHER,
                   f'--first={first}', f'--second={second}',
                   f'--board={ROOT / "boards" / (board + ".txt")}',
                   f'--time={seconds_per_move}', '--playmode=rows']
        # PYTHONPATH lets the game find simulate_game.py and the agent modules
        # although it runs in another directory.
        environment = dict(os.environ, PYTHONPATH=str(ROOT))
        output = subprocess.run(command, cwd=workdir, env=environment,
                                capture_output=True, text=True).stdout
    result = parse_game_output(output)
    result['seconds'] = round(time.time() - started)
    return result


def parse_game_output(output: str) -> dict:
    """Extract winner, scores and the number of taboo moves from the game log."""
    taboo = {1: 0, 2: 0}
    scores = (0, 0)
    winner, ended_by = 'unknown', 'error'      # stays like this if the game crashed
    player = 1
    for line in output.splitlines():
        if match := re.match(r'Calculate a move for player (\d)', line):
            player = int(match.group(1))
        elif line.startswith('The sudoku has no solution after the move'):
            taboo[player] += 1                 # the oracle rejected this move
        elif match := re.match(r'Score: (-?\d+) - (-?\d+)', line):
            scores = (int(match.group(1)), int(match.group(2)))
        elif 'wins the game' in line:
            winner = 'first' if 'Player 1 wins' in line else 'second'
            # A line with a reason ("Error: ..." / "No move was supplied.") means
            # the loser was disqualified instead of being beaten on points.
            ended_by = 'score' if line.startswith('Player') else 'forfeit'
        elif 'The game ends in a draw' in line:
            winner, ended_by = 'draw', 'score'
    return dict(winner=winner, ended_by=ended_by,
                score_first=scores[0], score_second=scores[1],
                taboo_first=taboo[1], taboo_second=taboo[2])


def planned_games(name: str, games_per_pairing: int) -> list:
    """List every game of an experiment as (board, time, first, second)."""
    experiment = EXPERIMENTS[name]
    games = []
    for board in experiment['boards']:
        for seconds in experiment['times']:
            for a, b in experiment['pairings']:
                for i in range(games_per_pairing):
                    # Alternate who starts: even games a first, odd games b first.
                    games.append((board, seconds, a, b) if i % 2 == 0 else (board, seconds, b, a))
    return games


def remove_finished(games: list, csv_path: Path, name: str) -> list:
    """Drop the games that an earlier (interrupted) run already logged."""
    if not csv_path.exists():
        return games
    remaining = list(games)
    with open(csv_path, newline='') as handle:
        for row in csv.DictReader(handle):
            game = (row['board'], float(row['time']), row['first'], row['second'])
            if row['experiment'] == name and game in remaining:
                remaining.remove(game)
    return remaining


def main():
    parser = argparse.ArgumentParser(description='Run an Assignment 2 experiment.')
    parser.add_argument('experiment', nargs='?', help='name of the experiment to run')
    parser.add_argument('--list', action='store_true', help='show the available experiments')
    parser.add_argument('--games', type=int, help='games per pairing (default: see EXPERIMENTS)')
    parser.add_argument('--workers', type=int, default=1, help='games played at the same time (default: 1)')
    parser.add_argument('--output', type=Path, default=RESULTS_DIR / 'results.csv',
                        help='CSV file to append to (default: results/results.csv)')
    args = parser.parse_args()

    if args.list or args.experiment not in EXPERIMENTS:
        for name, experiment in EXPERIMENTS.items():
            count = len(planned_games(name, experiment['games']))
            print(f'{name:10s} {count:4d} games  boards={experiment["boards"]} times={experiment["times"]}')
        return

    name = args.experiment
    games = planned_games(name, args.games or EXPERIMENTS[name]['games'])
    todo = remove_finished(games, args.output, name)
    print(f'Experiment "{name}": {len(games)} games planned, {len(todo)} still to play.')

    args.output.parent.mkdir(parents=True, exist_ok=True)
    is_new_file = not args.output.exists()
    with open(args.output, 'a', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_COLUMNS)
        if is_new_file:
            writer.writeheader()
        # Threads are enough here: each thread just waits for its own
        # simulate_game.py process, which does the actual work.
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            def run(game):
                board, seconds, first, second = game
                return game, play_game(first, second, board, seconds)
            for done, (game, result) in enumerate(pool.map(run, todo), start=1):
                board, seconds, first, second = game
                writer.writerow(dict(result, experiment=name, board=board, time=seconds,
                                     first=first, second=second))
                handle.flush()                 # keep the file up to date after every game
                print(f'[{done}/{len(todo)}] {board} {seconds}s  {first} - {second}: '
                      f'{result["score_first"]}-{result["score_second"]} '
                      f'({result["winner"]}, by {result["ended_by"]})')


if __name__ == '__main__':
    main()
