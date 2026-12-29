# Reproducible simulation suite

Author/research lead: Michael Stephen Costa. Original scenario design assisted by Google Gemini; portfolio implementation corrects analytical calibration and stopping-boundary issues. Source: [December 29 research discussion](https://share.gemini.google/k6mLVG48OgKD).

## Run

Python 3.10+; no third-party packages.

```bash
python experiments/casino_risk.py --self-test
python experiments/casino_risk.py --output casino_results.csv
python experiments/casino_risk.py --game blackjack --output blackjack_results.csv
```

Supported independent experiments: `blackjack`, `video-poker`, `craps`, `baccarat`, `pai-gow`, `carnival-poker`, `slots`, `big-six`, `roulette`, and `keno`. Each supports 20,000 trials by default and a repeatable seed.

## Outputs

- Four fixed-turnover experiments (5, 10, 15, 20 rounds).
- Two capped-exposure path tests (all capital exposed or 20% exposed).
- Mean ending value, mean loss, 95% Monte Carlo confidence interval, median, P10/P90, bottom-five-percent mean, loss and profit frequencies, empirical survival curve, exposure-account ruin and first-passage frequencies.
- Generate the default results CSV locally by executing the published script with seed 42.
- [Study findings and limitations](../CASINO-RISK-ASSESSMENT.md).

The modeled per-round loss rate is calibrated analytically: for a positive payout probability p and supplied edge e, gross payout on a hit is (1-e)/p times stake. This eliminates arbitrary sample-mean rescaling. Except for ordinary even-money American roulette, these are **synthetic proxies**, not game-specific card, dice, reel or paytable implementations. In particular, the hit frequencies are illustrative and may combine actual wins and pushes. Results are sensitive to those inputs; strategies or relative rankings are not established for real casino conditions.

Lower total turnover reduces expected loss at a fixed negative edge. Staged exposure limits funds at risk but does not alter the odds. No wagering is the zero-loss reference case.

The self-test checks calibration, exact roulette EV, quantile arithmetic, and capital/accounting boundaries. Default run: 60 scenario summaries across 10 profiles.
