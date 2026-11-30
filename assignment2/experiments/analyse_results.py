#!/usr/bin/env python3
"""
Turn the game log written by run_experiments.py into tables and statistics.

Usage (from the repository root):

  python assignment2/experiments/analyse_results.py
  python assignment2/experiments/analyse_results.py path/to/results.csv

The report is printed and also saved next to the CSV as a Markdown file.

What is computed for every pairing "A vs B"
-------------------------------------------
* Wins / draws / losses of A, and A's score rate = (wins + draws / 2) / games.
* A 95% confidence interval for the score rate (Wilson score interval). It
  answers: given this many games, in which range does A's true score rate
  plausibly lie? If the interval does not contain 50%, A and B differ.
* A p-value from the exact two-sided sign test (a binomial test). Null
  hypothesis: A and B are equally strong, so each decided game is a fair coin
  flip (draws carry no information about who is stronger and are left out).
  The p-value is the probability of a result at least as lopsided as the
  observed one if that were true; below 0.05 is the usual threshold.
* The average score margin (A's points minus B's points) per game.
* A's score rate when moving first and when moving second.
* The average number of taboo moves (moves rejected by the oracle) per game.

Only the Python standard library is used.
"""

import csv
import math
import sys
from collections import defaultdict
from pathlib import Path

DEFAULT_CSV = Path(__file__).resolve().parent / 'results' / 'results.csv'


def wilson_interval(successes: float, n: int, z: float = 1.96) -> tuple:
    """95% Wilson score interval for a proportion (z = 1.96)."""
    if n == 0:
        return 0.0, 1.0
    p = successes / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, centre - half), min(1.0, centre + half)


def sign_test(wins: int, losses: int) -> float:
    """
    Exact two-sided binomial test of "wins and losses are equally likely".

    Under the null hypothesis the number of wins among n = wins + losses
    decided games follows Binomial(n, 0.5). The p-value adds up the
    probabilities of all outcomes that are at most as likely as the observed
    one (for p = 0.5: all outcomes at least as far from n / 2).
    """
    n = wins + losses
    if n == 0:
        return 1.0
    distance = abs(wins - n / 2)
    extreme = sum(math.comb(n, k) for k in range(n + 1) if abs(k - n / 2) >= distance)
    return extreme / 2 ** n


def short(agent: str) -> str:
    """'assignment2.agents.a2_mcts' -> 'a2_mcts' (keeps tables readable)."""
    return agent.split('.')[-1]


def percent(x: float) -> str:
    return f'{100 * x:.0f}%'


def summarise(games: list, a: str) -> dict:
    """Statistics of agent `a` over a list of games (CSV rows) it played in."""
    stats = defaultdict(float)
    for game in games:
        a_is_first = game['first'] == a
        mine, theirs = ('first', 'second') if a_is_first else ('second', 'first')
        side = 'as_first' if a_is_first else 'as_second'
        stats['games'] += 1
        stats[side + '_games'] += 1
        if game['winner'] == mine:
            stats['wins'] += 1
            stats[side + '_points'] += 1
        elif game['winner'] == 'draw':
            stats['draws'] += 1
            stats[side + '_points'] += 0.5
        elif game['winner'] == theirs:
            stats['losses'] += 1
        stats['margin'] += int(game['score_' + mine]) - int(game['score_' + theirs])
        stats['taboo_a'] += int(game['taboo_' + mine])
        stats['taboo_b'] += int(game['taboo_' + theirs])
        stats['forfeits'] += game['ended_by'] != 'score'
    return stats


def report(csv_path: Path) -> str:
    with open(csv_path, newline='') as handle:
        rows = list(csv.DictReader(handle))

    # Group the games by experiment setting and by pair of agents. "A" is the
    # agent that moved first in the pair's first logged game, which is the
    # agent named first in the experiment definition.
    groups = {}
    for row in rows:
        setting = (row['experiment'], row['board'], row['time'])
        pair = (row['first'], row['second'])
        if (*setting, pair[::-1]) in groups:
            pair = pair[::-1]
        groups.setdefault((*setting, pair), []).append(row)

    lines = [f'# Experiment results ({len(rows)} games from {csv_path.name})', '']
    setting = None
    # sorted() is stable: within one setting the pairings keep their order.
    for (experiment, board, seconds, (a, b)), games in sorted(groups.items(), key=lambda item: item[0][:3]):
        if (experiment, board, seconds) != setting:
            setting = (experiment, board, seconds)
            lines += ['', f'## {experiment}: board {board}, {seconds} s per move', '',
                      '| A | B | games | A wins | draws | B wins | A score rate | 95% CI '
                      '| p-value | avg margin | A as first | A as second | taboo A / B | forfeits |',
                      '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|']
        s = summarise(games, a)
        n = int(s['games'])
        points = s['wins'] + s['draws'] / 2
        low, high = wilson_interval(points, n)
        as_first = s['as_first_points'] / s['as_first_games'] if s['as_first_games'] else 0
        as_second = s['as_second_points'] / s['as_second_games'] if s['as_second_games'] else 0
        lines.append(
            f'| {short(a)} | {short(b)} | {n} | {s["wins"]:.0f} | {s["draws"]:.0f} | {s["losses"]:.0f} '
            f'| {percent(points / n)} | {percent(low)}-{percent(high)} '
            f'| {sign_test(int(s["wins"]), int(s["losses"])):.3f} | {s["margin"] / n:+.1f} '
            f'| {percent(as_first)} | {percent(as_second)} '
            f'| {s["taboo_a"] / n:.1f} / {s["taboo_b"] / n:.1f} | {s["forfeits"]:.0f} |')

    # Does moving first matter? Count over all games of the 3x3 board.
    decided = [r for r in rows if r['winner'] in ('first', 'second')]
    first_wins = sum(r['winner'] == 'first' for r in decided)
    lines += ['', '## Advantage of moving first (all games)', '',
              f'The first player won {first_wins} of {len(decided)} decided games '
              f'({percent(first_wins / len(decided)) if decided else "n/a"}); '
              f'sign test p = {sign_test(first_wins, len(decided) - first_wins):.3f}.', '',
              'Note: this pools all pairings, so it only shows whether a first-move '
              'advantage exists at all. Every pairing is balanced (each agent starts '
              'half of the games), so the comparisons above are not biased by it.']
    return '\n'.join(lines) + '\n'


def main():
    csv_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_CSV
    text = report(csv_path)
    print(text)
    csv_path.with_suffix('.md').write_text(text)


if __name__ == '__main__':
    main()
