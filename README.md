# Roulette Risk Analysis

**Michael Stephen Costa · December 2026**  
*Applied probability · Monte Carlo simulation · Statistical risk communication*

This independent, Gemini-assisted experiment studies how outcomes vary across standard roulette wager categories, even when theoretical expected value is identical. It extends the earlier [Maryland Keno study](https://github.com/LiboKilo/Keno-Experimenty-Concise).

## Research design

- 20,000 simulated sessions per configuration; deterministic seed of 42
- Hypothetical $250 total turnover allocated across 5, 10, 15, or 20 independent spins
- American (38 pockets) and European (37 pockets) variants, with standard payouts
- Outcome measures: mean ending value, net loss, probability of ending below the initial amount, and dispersion

The fixed-turnover model does not reinvest payouts and is not a live bankroll simulation.

## Key finding: equal expectation, unequal risk

Under standard American roulette payouts, the four ordinary wager categories below return **$236.84 on average per $250 in total turnover**. The theoretical mean loss is $13.16 (5.263%). The figures below are exact binomial calculations for ten independent spins in the experiment, not estimated casino performance.

| Coverage category | Mean ending value | Standard deviation | Probability of zero return |
|---|---:|---:|---:|
| 18 numbers | $236.84 | $78.95 | 0.16% |
| 12 numbers | $236.84 | $110.24 | 2.25% |
| 6 numbers | $236.84 | $172.97 | 17.93% |
| 1 number | $236.84 | $455.57 | 76.59% |

The same ordinary payouts on a European single-zero wheel imply $243.24 expected gross return per $250 turnover, or a 2.703% theoretical loss. Special bets/rules may differ. Neither variant produces a positive expectation. Choosing a different coverage profile changes risk, not the ordinary payout's expected edge. Avoiding wagering is the zero-loss benchmark.

### Analytical validation

For a category covering k pockets out of W, with net payout multiplier m and n independent spins:

- Hit probability = k / W.
- Number of hits follows Binomial(n, k / W).
- Expected ending return = total turnover × (m + 1) × k / W.
- Probability of zero total return = (1 − k / W) raised to n.

These formulas provide deterministic checks on the simulation. They do not predict which number will appear next.

## Broader casino research

[Run the Python simulation suite](experiments/README.md) — ten research profiles, 20,000 trials per configuration, repeatable seeds, CSV output, and analytical self-tests.

[Read the ten-game risk assessment, findings and model limitations](CASINO-RISK-ASSESSMENT.md).

Related work: [Maryland Keno](https://github.com/LiboKilo/Keno-Experimenty-Concise) · [Gemini-assisted research source](https://share.gemini.google/R7NdX4BqOX9D).

This project is an educational risk-literacy and analytics case study, not a betting system or financial recommendation.
