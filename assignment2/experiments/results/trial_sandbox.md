# Experiment results (26 games from trial_sandbox.csv)


## ablation: board empty-3x3, 1.0 s per move

| A | B | games | A wins | draws | B wins | A score rate | 95% CI | p-value | avg margin | A as first | A as second | taboo A / B | forfeits |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| a2_material | team67_A1 | 2 | 2 | 0 | 0 | 100% | 34%-100% | 0.500 | +25.0 | 100% | 100% | 0.0 / 9.5 | 0 |
| a2_alphabeta | a2_material | 2 | 2 | 0 | 0 | 100% | 34%-100% | 0.500 | +32.5 | 100% | 100% | 0.0 / 0.0 | 0 |
| team67_A2 | a2_nopass | 2 | 2 | 0 | 0 | 100% | 34%-100% | 0.500 | +12.5 | 100% | 100% | 0.5 / 0.0 | 0 |

## main: board empty-3x3, 1.0 s per move

| A | B | games | A wins | draws | B wins | A score rate | 95% CI | p-value | avg margin | A as first | A as second | taboo A / B | forfeits |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| a2_alphabeta | a2_mcts | 2 | 0 | 0 | 2 | 0% | 0%-66% | 0.500 | -20.0 | 0% | 0% | 0.0 / 0.0 | 0 |
| a2_alphabeta | a2_hybrid | 2 | 0 | 0 | 2 | 0% | 0%-66% | 0.500 | -16.5 | 0% | 0% | 0.0 / 0.0 | 0 |
| a2_alphabeta | team67_A1 | 2 | 2 | 0 | 0 | 100% | 34%-100% | 0.500 | +38.0 | 100% | 100% | 0.0 / 5.0 | 0 |
| a2_alphabeta | greedy_player | 2 | 2 | 0 | 0 | 100% | 34%-100% | 0.500 | +38.0 | 100% | 100% | 0.0 / 10.5 | 0 |
| a2_mcts | a2_hybrid | 2 | 1 | 0 | 1 | 50% | 9%-91% | 1.000 | -7.0 | 0% | 100% | 0.0 / 0.5 | 0 |
| a2_mcts | team67_A1 | 2 | 2 | 0 | 0 | 100% | 34%-100% | 0.500 | +30.0 | 100% | 100% | 0.0 / 7.0 | 0 |
| a2_mcts | greedy_player | 2 | 2 | 0 | 0 | 100% | 34%-100% | 0.500 | +32.5 | 100% | 100% | 0.0 / 5.0 | 0 |
| a2_hybrid | team67_A1 | 2 | 2 | 0 | 0 | 100% | 34%-100% | 0.500 | +34.5 | 100% | 100% | 0.0 / 3.0 | 0 |
| a2_hybrid | greedy_player | 2 | 2 | 0 | 0 | 100% | 34%-100% | 0.500 | +34.5 | 100% | 100% | 0.0 / 3.0 | 0 |
| team67_A1 | greedy_player | 2 | 1 | 0 | 1 | 50% | 9%-91% | 1.000 | +8.5 | 0% | 100% | 12.0 / 14.0 | 0 |

## Advantage of moving first (all games)

The first player won 11 of 26 decided games (42%); sign test p = 0.557.

Note: this pools all pairings, so it only shows whether a first-move advantage exists at all. Every pairing is balanced (each agent starts half of the games), so the comparisons above are not biased by it.
