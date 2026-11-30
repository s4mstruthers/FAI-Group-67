# Experiment results (538 games from results.csv)


## ablation: board empty-3x3, 1.0 s per move

| A | B | games | A wins | draws | B wins | A score rate | 95% CI | p-value | avg margin | A as first | A as second | taboo A / B | forfeits |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| a2_material | team67_A1 | 20 | 20 | 0 | 0 | 100% | 84%-100% | 0.000 | +24.8 | 100% | 100% | 0.0 / 9.4 | 0 |
| a2_alphabeta | a2_material | 20 | 20 | 0 | 0 | 100% | 84%-100% | 0.000 | +29.3 | 100% | 100% | 0.0 / 0.0 | 0 |
| team67_A2 | a2_nopass | 20 | 17 | 0 | 3 | 85% | 64%-95% | 0.003 | +9.1 | 90% | 80% | 0.4 / 0.0 | 0 |

## boards: board empty-2x2, 1.0 s per move

| A | B | games | A wins | draws | B wins | A score rate | 95% CI | p-value | avg margin | A as first | A as second | taboo A / B | forfeits |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| team67_A2 | greedy_player | 4 | 4 | 0 | 0 | 100% | 51%-100% | 0.125 | +13.2 | 100% | 100% | 0.0 / 0.0 | 0 |

## boards: board empty-2x3, 1.0 s per move

| A | B | games | A wins | draws | B wins | A score rate | 95% CI | p-value | avg margin | A as first | A as second | taboo A / B | forfeits |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| team67_A2 | greedy_player | 4 | 4 | 0 | 0 | 100% | 51%-100% | 0.125 | +22.5 | 100% | 100% | 0.0 / 2.8 | 0 |

## boards: board empty-3x4, 1.0 s per move

| A | B | games | A wins | draws | B wins | A score rate | 95% CI | p-value | avg margin | A as first | A as second | taboo A / B | forfeits |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| team67_A2 | greedy_player | 4 | 4 | 0 | 0 | 100% | 51%-100% | 0.125 | +44.0 | 100% | 100% | 0.0 / 4.8 | 0 |

## boards: board empty-4x4, 1.0 s per move

| A | B | games | A wins | draws | B wins | A score rate | 95% CI | p-value | avg margin | A as first | A as second | taboo A / B | forfeits |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| team67_A2 | greedy_player | 4 | 4 | 0 | 0 | 100% | 51%-100% | 0.125 | +59.8 | 100% | 100% | 0.0 / 14.8 | 0 |

## long: board empty-3x3, 5.0 s per move

| A | B | games | A wins | draws | B wins | A score rate | 95% CI | p-value | avg margin | A as first | A as second | taboo A / B | forfeits |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| a2_hybrid | a2_mcts | 10 | 10 | 0 | 0 | 100% | 72%-100% | 0.002 | +24.4 | 100% | 100% | 0.2 / 0.0 | 0 |
| a2_hybrid | a2_alphabeta | 10 | 10 | 0 | 0 | 100% | 72%-100% | 0.002 | +16.9 | 100% | 100% | 0.0 / 0.0 | 0 |
| a2_alphabeta | a2_mcts | 10 | 0 | 0 | 10 | 0% | 0%-28% | 0.002 | -14.0 | 0% | 0% | 0.0 / 0.0 | 0 |
| team67_A2 | team67_A1 | 10 | 10 | 0 | 0 | 100% | 72%-100% | 0.002 | +39.8 | 100% | 100% | 0.0 / 6.3 | 0 |
| team67_A2 | greedy_player | 10 | 10 | 0 | 0 | 100% | 72%-100% | 0.002 | +41.9 | 100% | 100% | 0.0 / 4.9 | 0 |

## main: board empty-3x3, 1.0 s per move

| A | B | games | A wins | draws | B wins | A score rate | 95% CI | p-value | avg margin | A as first | A as second | taboo A / B | forfeits |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| a2_alphabeta | a2_mcts | 20 | 2 | 0 | 18 | 10% | 3%-30% | 0.000 | -9.2 | 0% | 20% | 0.0 / 0.0 | 0 |
| a2_alphabeta | a2_hybrid | 20 | 1 | 0 | 19 | 5% | 1%-24% | 0.000 | -14.7 | 0% | 10% | 0.2 / 0.1 | 0 |
| a2_alphabeta | team67_A1 | 20 | 20 | 0 | 0 | 100% | 84%-100% | 0.000 | +39.3 | 100% | 100% | 0.0 / 6.4 | 0 |
| a2_alphabeta | greedy_player | 20 | 20 | 0 | 0 | 100% | 84%-100% | 0.000 | +38.2 | 100% | 100% | 0.0 / 6.7 | 0 |
| a2_mcts | a2_hybrid | 20 | 2 | 0 | 18 | 10% | 3%-30% | 0.000 | -23.6 | 20% | 0% | 0.0 / 0.3 | 0 |
| a2_mcts | team67_A1 | 20 | 20 | 0 | 0 | 100% | 84%-100% | 0.000 | +31.3 | 100% | 100% | 0.0 / 8.0 | 0 |
| a2_mcts | greedy_player | 20 | 20 | 0 | 0 | 100% | 84%-100% | 0.000 | +34.1 | 100% | 100% | 0.0 / 6.0 | 0 |
| a2_hybrid | team67_A1 | 20 | 20 | 0 | 0 | 100% | 84%-100% | 0.000 | +37.5 | 100% | 100% | 0.0 / 5.9 | 0 |
| a2_hybrid | greedy_player | 20 | 20 | 0 | 0 | 100% | 84%-100% | 0.000 | +38.4 | 100% | 100% | 0.0 / 4.8 | 0 |
| team67_A1 | greedy_player | 20 | 8 | 1 | 11 | 42% | 24%-64% | 0.648 | +1.9 | 15% | 70% | 11.3 / 10.2 | 0 |

## smoke: board empty-2x2, 0.5 s per move

| A | B | games | A wins | draws | B wins | A score rate | 95% CI | p-value | avg margin | A as first | A as second | taboo A / B | forfeits |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| team67_A2 | greedy_player | 2 | 2 | 0 | 0 | 100% | 34%-100% | 0.500 | +11.0 | 100% | 100% | 0.0 / 0.0 | 0 |

## time: board empty-3x3, 0.5 s per move

| A | B | games | A wins | draws | B wins | A score rate | 95% CI | p-value | avg margin | A as first | A as second | taboo A / B | forfeits |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| a2_alphabeta | a2_mcts | 10 | 0 | 1 | 9 | 5% | 1%-34% | 0.004 | -11.5 | 10% | 0% | 0.0 / 0.0 | 0 |
| a2_alphabeta | a2_hybrid | 10 | 2 | 0 | 8 | 20% | 6%-51% | 0.109 | -8.4 | 0% | 40% | 0.1 / 0.0 | 0 |
| a2_mcts | a2_hybrid | 10 | 1 | 0 | 9 | 10% | 2%-40% | 0.021 | -19.6 | 20% | 0% | 0.0 / 0.2 | 0 |
| team67_A2 | team67_A1 | 10 | 10 | 0 | 0 | 100% | 72%-100% | 0.002 | +36.8 | 100% | 100% | 0.0 / 6.0 | 0 |
| team67_A2 | greedy_player | 10 | 10 | 0 | 0 | 100% | 72%-100% | 0.002 | +36.6 | 100% | 100% | 0.0 / 4.3 | 0 |

## tune: board empty-3x3, 1.0 s per move

| A | B | games | A wins | draws | B wins | A score rate | 95% CI | p-value | avg margin | A as first | A as second | taboo A / B | forfeits |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| a2_cand3 | a2_hybrid | 20 | 11 | 0 | 9 | 55% | 34%-74% | 0.824 | +0.4 | 40% | 70% | 0.6 / 0.2 | 0 |
| a2_cand12 | a2_hybrid | 20 | 11 | 0 | 9 | 55% | 34%-74% | 0.824 | +0.5 | 60% | 50% | 0.6 / 0.5 | 0 |
| a2_rank2 | a2_hybrid | 20 | 10 | 0 | 10 | 50% | 30%-70% | 1.000 | -0.8 | 50% | 50% | 0.6 / 0.6 | 0 |
| a2_rank4 | a2_hybrid | 20 | 10 | 0 | 10 | 50% | 30%-70% | 1.000 | -0.5 | 70% | 30% | 0.3 / 0.3 | 0 |
| a2_end10 | a2_hybrid | 20 | 12 | 0 | 8 | 60% | 39%-78% | 0.503 | -0.5 | 60% | 60% | 0.3 / 0.2 | 0 |
| a2_end18 | a2_hybrid | 20 | 7 | 0 | 13 | 35% | 18%-57% | 0.263 | -4.1 | 30% | 40% | 0.4 / 0.6 | 0 |
| a2_explore035 | a2_hybrid | 20 | 6 | 0 | 14 | 30% | 15%-52% | 0.115 | -3.0 | 20% | 40% | 0.6 / 0.8 | 0 |
| a2_explore140 | a2_hybrid | 20 | 8 | 0 | 12 | 40% | 22%-61% | 0.503 | -2.6 | 60% | 20% | 0.5 / 0.5 | 0 |

## Advantage of moving first (all games)

The first player won 265 of 536 decided games (49%); sign test p = 0.829.

Note: this pools all pairings, so it only shows whether a first-move advantage exists at all. Every pairing is balanced (each agent starts half of the games), so the comparisons above are not biased by it.
