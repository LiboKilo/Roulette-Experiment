"""Cross-game casino risk research: calibrated synthetic outcome profiles.

Michael Stephen Costa | Gemini-assisted research, portfolio implementation.
No real-money play or prediction. Not a full card, dice, or slot simulator.
Python 3.10+; standard library only.
"""
from __future__ import annotations
import argparse
import csv
import math
import random
import statistics
from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True)
class Profile:
    label: str
    edge: float
    hit: float
    note: str

    @property
    def gross_multiplier(self) -> float:
        """Conditional gross payout, calibrated analytically, not from a sample."""
        return (1 - self.edge) / self.hit

# The Gemini shared conversation supplies these approximate edges and hit rates.
# The gross multiplier is derived; it is not a real casino paytable.
PROFILES = {
    "blackjack": Profile("Blackjack (3:2 basic proxy)", .005, .491, "No actual card dealing, pushes, splits, or doubles"),
    "video-poker": Profile("Video poker (9/6 JoB proxy)", .008, .452, "No hand rankings or actual paytable"),
    "craps": Profile("Craps (pass + odds proxy)", .010, .493, "No point cycles or variable odds stakes"),
    "baccarat": Profile("Baccarat (banker proxy)", .0106, .459, "No drawing rules, ties, or separate commission"),
    "pai-gow": Profile("Face-up Pai Gow proxy", .018, .700, "Hit probability folds in pushes; no actual hand outcomes"),
    "carnival-poker": Profile("Carnival poker proxy", .028, .440, "Combines Three Card Poker / UTH; no separate raises"),
    "roulette": Profile("American roulette even-money", 2/38, 18/38, "Exact standard even-money outcome distribution"),
    "slots": Profile("Slots (low/mid-volatility proxy)", .090, .300, "No machine-specific reel or bonus data"),
    "big-six": Profile("Big Six Wheel proxy", .135, .250, "No wheel layout or denomination-specific paytable"),
    "keno": Profile("Maryland Keno (4–5 spot proxy)", .280, .240, "No full match-count paytable or bonus mechanics"),
}

def quantile(values: list[float], p: float) -> float:
    ordered = sorted(values)
    idx = p * (len(ordered) - 1)
    lo = int(idx)
    hi = min(lo + 1, len(ordered) - 1)
    return ordered[lo] + (idx - lo) * (ordered[hi] - ordered[lo])

def summarize(values: list[float], budget: float) -> dict:
    n = len(values)
    avg = statistics.mean(values)
    sd = statistics.stdev(values) if n > 1 else 0.0
    tail = sorted(values)[:max(1, math.ceil(.05 * n))]
    return {
        "mean_ending_usd": avg, "mean_net_usd": avg-budget,
        "mean_ci95_low": avg-1.96*sd/math.sqrt(n),
        "mean_ci95_high": avg+1.96*sd/math.sqrt(n),
        "median_ending_usd": quantile(values,.5),
        "p10_ending_usd": quantile(values,.1),
        "p90_ending_usd": quantile(values,.9),
        "worst_5pct_mean_ending_usd": statistics.mean(tail),
        "loss_pct": 100*sum(v < budget-1e-8 for v in values)/n,
        "zero_pct": 100*sum(v <= 1e-8 for v in values)/n,
        "profit_pct": 100*sum(v > budget+1e-8 for v in values)/n,
    }

def fixed_turnover(profile: Profile, budget: float, rounds: int, trials: int,
                   rng: random.Random) -> dict:
    """Budget is fully wagered once; returns are retained and not reinvested."""
    stake = budget / rounds
    payout = profile.gross_multiplier
    returns = [sum(rng.random() < profile.hit for _ in range(rounds))*stake*payout
               for _ in range(trials)]
    summary = summarize(returns, budget)
    summary["theory_mean_ending_usd"] = budget*(1-profile.edge)
    return summary

def stopped_paths(profile: Profile, budget: float, cap: float, rounds: int,
                  trials: int, rng: random.Random) -> dict:
    """Synthetic risk-boundary stress test.

    Only cap dollars are exposed; remainder is held outside the simulated account.
    Stakes are fixed and bounded by the exposed account. No reloads. A path stops
    at insufficient funds, a total $375-equivalent upper boundary, or the horizon.
    Target is purely a diagnostic threshold, not an optimal cash-out rule.
    """
    stake = budget / rounds
    reserve = budget - cap
    target = budget * 1.5
    final, turnovers = [], []
    ruin = goal = 0
    survival = [0] * (rounds+1)
    for _ in range(trials):
        cash, turnover, status = cap, 0.0, "active"
        survival[0] += cash >= stake-1e-8
        for t in range(1, rounds+1):
            if status == "active":
                if cash < stake-1e-8:
                    status = "ruin"
                else:
                    cash -= stake
                    turnover += stake
                    if rng.random() < profile.hit:
                        cash += stake*profile.gross_multiplier
                    if cash + reserve >= target-1e-8:
                        status = "goal"
                    elif cash < stake-1e-8:
                        status = "ruin"
            survival[t] += status != "ruin"
        ruin += status == "ruin"
        goal += status == "goal"
        final.append(max(0,cash) + reserve)
        turnovers.append(turnover)
    result = summarize(final,budget)
    mean_turnover=statistics.mean(turnovers)
    result.update(mean_turnover_usd=mean_turnover,
                  theory_mean_ending_usd=budget-profile.edge*mean_turnover,
                  goal_before_ruin_pct=100*goal/trials,
                  exposed_account_ruin_pct=100*ruin/trials,
                  survival_pct_at_horizon=100*survival[-1]/trials,
                  survival_curve_pct=";".join(f"{100*x/trials:.2f}" for x in survival))
    return result

def self_test() -> None:
    for p in PROFILES.values():
        assert math.isclose(p.hit*p.gross_multiplier,1-p.edge)
        assert 0 < p.hit <= 1 and 0 <= p.edge < 1
    assert math.isclose(PROFILES["roulette"].gross_multiplier,2)
    assert math.isclose(250*(1-PROFILES["roulette"].edge),236.8421052631579)
    assert quantile([0,10],.5)==5
    assert summarize([0,100,200],100)["profit_pct"] == 100/3
    for cap in (50,250):
        a=stopped_paths(PROFILES["slots"],250,cap,20,100,random.Random(1))
        assert a["mean_ending_usd"] >= 250-cap
        assert a["goal_before_ruin_pct"]+a["exposed_account_ruin_pct"] <= 100
        assert a["mean_turnover_usd"] <= 250+1e-8
    print("All analytical and accounting self-tests passed.")

def main() -> None:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game",choices=["all",*PROFILES],default="all")
    parser.add_argument("--trials",type=int,default=20_000)
    parser.add_argument("--budget",type=float,default=250)
    parser.add_argument("--seed",type=int,default=42)
    parser.add_argument("--output",type=Path,default=Path("casino_results.csv"))
    parser.add_argument("--self-test",action="store_true")
    args=parser.parse_args()
    if args.self_test:
        self_test()
        return
    if args.trials < 2 or args.budget <= 0 or not math.isfinite(args.budget):
        parser.error("trials must be >= 2 and budget finite and positive")
    selected=PROFILES if args.game=="all" else {args.game:PROFILES[args.game]}
    rows=[]
    rng=random.Random(args.seed)
    for key,p in selected.items():
        context=dict(game=key,profile=p.label,assumed_edge_pct=100*p.edge,
                     assumed_hit_pct=100*p.hit,trial_count=args.trials,seed=args.seed,
                     budget_usd=args.budget,model_limit=p.note)
        for n in (5,10,15,20):
            rows.append({**context,"experiment":"fixed_turnover","rounds":n,
                         **fixed_turnover(p,args.budget,n,args.trials,rng)})
        for fraction in (1,.2):
            rows.append({**context,"experiment":f"stopped_path_{fraction:g}_exposure","rounds":20,
                         **stopped_paths(p,args.budget,args.budget*fraction,20,args.trials,rng)})
    fields=list(dict.fromkeys(k for row in rows for k in row))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: round(v,6) if isinstance(v,float) else v for k,v in row.items()})
    print("SYNTHETIC PROFILES — not actual casino predictions")
    print(f"{'Game':18} {'Theory $':>11} {'Mean $':>11} {'Loss %':>9} {'P10 $':>10}")
    for row in rows:
        if row["experiment"]=="fixed_turnover" and row["rounds"]==10:
            print(f'{row["game"]:18} {row["theory_mean_ending_usd"]:11.2f} {row["mean_ending_usd"]:11.2f} {row["loss_pct"]:9.1f} {row["p10_ending_usd"]:10.2f}')
    print(f"Wrote {len(rows)} rows: {args.output}")

if __name__=="__main__":
    main()
