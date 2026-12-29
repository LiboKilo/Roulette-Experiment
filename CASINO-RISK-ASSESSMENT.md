# Casino Risk Assessment | Cross-game research notes

**Michael Stephen Costa · Independent analytics portfolio · December 2026**  
**Methods:** Monte Carlo simulation, probability theory, expected value, distribution analysis, sensitivity analysis, and risk communication.

## Executive summary

This Gemini-assisted research project compares hypothetical gambling outcomes to make the financial risks of random games easier to understand. The core experiment uses 20,000 simulated sessions per game, a notional $250 starting budget, and ten decisions. A separate five-profile extension explores 10,000 paths over 20 decisions. These are simulations, not observed casino results.

The central finding is that **expected return, probability of a profit, and probability of a substantial loss are different quantities**. A positive short-term result is possible even in a negative-expectation game. A favorable-looking average is not a guarantee or a prediction of an individual outcome.

## Return comparison across the ten study profiles

The following is a **model-input comparison**, not a measured or externally validated estimate of real casino payouts. Expected ending value is calculated as $250 × (1 − assumed edge), under exactly $250 in total turnover.

| Study profile | Assumed edge | Modeled mean ending value | Modeled mean loss |
|---|---:|---:|---:|
| Blackjack (3:2, basic-strategy profile) | 0.50% | $248.75 | $1.25 |
| Video poker (9/6 Jacks or Better profile) | 0.80% | $248.00 | $2.00 |
| Craps (pass plus odds profile) | 1.00% | $247.50 | $2.50 |
| Baccarat (banker profile) | 1.06% | $247.35 | $2.65 |
| Face-up Pai Gow | 1.80% | $245.50 | $4.50 |
| Carnival poker (Three Card Poker / Ultimate Texas Hold'em proxy) | 2.80% | $243.00 | $7.00 |
| American roulette (0/00) | 5.26% | $236.85 | $13.15 |
| Slots (illustrative low/mid-volatility profile) | 9.00% | $227.50 | $22.50 |
| Big Six wheel | 13.50% | $216.25 | $33.75 |
| Maryland Keno (4–5 spot proxy) | 28.00% | $180.00 | $70.00 |

In this model, the lower assumed edges preserve more capital in expectation at equal turnover. The no-wager benchmark preserves the entire $250 and has no gambling loss. The table does **not** establish that any game is an investment, nor that one profile is universally better: paytables, commissions, player decisions, bet denomination, pushes, additional required stakes, and actual game rules can materially change results. The rounded roulette input differs slightly from its exact mathematical edge.

## Key analytical insights

- **Expected return:** For a fixed negative edge and total amount wagered, expected loss is edge × turnover, regardless of the number of transactions. Spending less in total reduces expected financial loss; recycling winnings increases exposure.
- **Volatility and expected value:** The roulette experiment provides a clean example: multiple ordinary American roulette wager categories have the same theoretical expected return yet very different dispersion and complete-loss probabilities. A higher hit frequency is not the same as a positive expected profit.
- **Capital at risk:** Staging capital, capping exposure, and stopping at a predetermined loss limit can constrain the amount exposed; they do not change the underlying probabilities or create a positive expectation. Doubling after losses increases the size of adverse-tail outcomes.
- **Time and turnover:** Decision frequency, stake size, and time under exposure influence expected loss. A low nominal edge does not necessarily mean a low aggregate loss if turnover is much larger.
- **Path dependence:** A terminal outcome exceeding a threshold is not equivalent to reaching that threshold first. First-passage comparisons must model the entire path and halt it at the specified boundary.
- **Tail risk:** Quantiles, probability of loss, and expected shortfall describe downside exposure more faithfully than the mean alone. Rare, large outcomes can make the mean unrepresentative of typical experiences.
- **Sensitivity:** Vary rules, payout parameters, initial exposure, decision frequency, and time horizon; distinguish mathematical assumptions from estimates with real data.

## Methods and validation status

| Component | Status / interpretation |
|---|---|
| Roulette binomial probability and expected return | Exact analytical benchmark independently calculated; see [roulette README](README.md). |
| Maryland Keno draw probabilities | Exact hypergeometric benchmark; see [Keno study](https://github.com/LiboKilo/Keno-Experimenty-Concise). |
| Ten-game Monte Carlo comparison | Exploratory synthetic profiles; terminal returns are rescaled to match supplied mean-return inputs. The means are therefore calibrated, not independently discovered. |
| Survival and first-passage extension | Exploratory prototype; the supplied code covers five profiles, not all ten. |
| VaR / expected shortfall, confidence intervals, rule sensitivity, Markov chains, dominance and regret | Candidate research methods; not all fully implemented or validated in the original experiment. |

### Known model limitations

1. The cross-game simulation uses simplified hit frequencies, payout multipliers and artificial bonus events. Its rescaling forces the mean to agree with the supplied edge; it cannot validate actual game mechanics or rare-event probabilities.
2. The first-passage prototype calculates an expected-value correction but does not apply it to its simulated increments. Consequently, some path results may not agree with the intended mathematical edge. Its nominal rack cap is also not enforced, and paths continue after reaching the target. A corrected simulation should implement absorbing boundaries and explicitly track all capital committed.
3. Realistic models require complete rules and payout distributions, including pushes, commissions, split/double decisions, variable wagers, bonus outcomes, and slot/paytable specifications. Grouped poker profiles should be separated before making game-specific claims.
4. Simulation uncertainty should be quantified using standard errors or bootstrap intervals, with analytical tests wherever possible. Data and code should be retained with a fixed seed, versioned assumptions and reproducible outputs.

## Source and attribution

Research concept and scenario design: Michael Stephen Costa. Google Gemini assisted with exploratory model/code drafting and discussion. The analytical benchmarks and limitations in this documentation were added as a portfolio review. Original shared research: [Gemini research conversation](https://share.gemini.google/R7NdX4BqOX9D).

**Educational purpose:** This project demonstrates quantitative risk analysis under uncertainty. It is not financial advice, a betting recommendation, or a system for predicting independent random outcomes.
