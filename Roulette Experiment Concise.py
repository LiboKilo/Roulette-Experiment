#!/usr/bin/env python
# coding: utf-8

# # The $250 Roulette Experiment: Which Bets Last vs. Which Bets Swing?
# 
# We tested **$250** on an **American roulette wheel** (`1–36`, plus `0` and `00`) across **20,000 simulated nights** to answer one simple question: **if you spread your money over 5, 10, 15, or 20 spins, how does where you bet change your night?**
# 
# Four styles, from steadiest to wildest:
# * **Steadiest (`A_Steadiest`)** — Red/Black, Odd/Even, High/Low *(18 numbers, pays 1:1)*
# * **Balanced (`B_Safest`)** — Dozens or Columns *(12 numbers, pays 2:1)*
# * **Fast Swings (`C_Fastest`)** — Six-Line *(6 numbers, pays 5:1)*
# * **Lottery Ticket (`D_Reckless`)** — Single Number *(1 number, pays 35:1)*

# In[4]:


# This is how we run the simulation and produce an easy to read table.

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

np.random.seed(42)
BUDGET = 250.0
N_SIMS = 20_000
SPIN_COUNTS = [5, 10, 15, 20]
WHEEL_TYPE = "american"  # Change to "european" for 37 pockets (one zero)
POCKETS = 38 if WHEEL_TYPE == "american" else 37

STRATEGIES = {
    "A_Steadiest": (18, 1),   # Red/Black, Odd/Even
    "B_Safest":    (12, 2),   # Dozens / Columns
    "C_Fastest":   (6,  5),   # Six-Line
    "D_Reckless":  (1, 35),   # Single Number
}

rows = []
dist_10 = {}

for n_spins in SPIN_COUNTS:
    wager = BUDGET / n_spins
    for name, (covered, mult) in STRATEGIES.items():
        wins = (np.random.random((N_SIMS, n_spins)) < (covered / POCKETS)).sum(axis=1)
        returns = wins * wager * (1 + mult)
        losses = n_spins - wins
        if n_spins == 10:
            dist_10[name] = returns
        rows.append({
            "Spins": n_spins,
            "Strategy": name,
            "Win_Per_Spin_%": round((covered / POCKETS) * 100, 1),
            "Walk_Away_Even_or_Up_%": round((returns >= BUDGET).mean() * 100, 1),
            "Double_Up_$500+_%": round((returns >= BUDGET * 2).mean() * 100, 1),
            "Triple_Up_$750+_%": round((returns >= BUDGET * 3).mean() * 100, 1),
            "Broke_$0_%": round((returns == 0).mean() * 100, 1),
            "Avg_Cash_Out_$": round(returns.mean(), 2),
            "Avg_Losing_Spins": round(losses.mean(), 1),
        })

df = pd.DataFrame(rows)
print(f"=== {WHEEL_TYPE.upper()} ROULETTE (${BUDGET:.0f} Budget, {N_SIMS:,} Simulated Nights) ===")
print(df.to_string(index=False))


# In[5]:


# Visual charts comapring risk vs reward
fig, axes = plt.subplots(2, 2, figsize=(13, 9))
fig.suptitle(f"{WHEEL_TYPE.title()} Roulette: What Happens to $250 Over 5–20 Spins", fontsize=14, fontweight="bold")

charts = [
    ("Walk_Away_Even_or_Up_%", "Chance to Leave Even or Ahead (%)", axes[0, 0]),
    ("Broke_$0_%", "Chance to Lose Everything ($0) (%)", axes[0, 1]),
    ("Double_Up_$500+_%", "Chance to Double Your Money ($500+) (%)", axes[1, 0]),
]

for col, title, ax in charts:
    for name in STRATEGIES:
        sub = df[df["Strategy"] == name]
        ax.plot(sub["Spins"], sub[col], marker="o", linewidth=2, label=name)
    ax.set_title(title)
    ax.set_xlabel("Spins Played")
    ax.grid(True, alpha=0.3)
    ax.legend()

axes[1, 1].boxplot(
    [np.clip(dist_10[k], 0, 1000) for k in STRATEGIES],
    labels=list(STRATEGIES.keys()),
    showmeans=True,
)
axes[1, 1].axhline(BUDGET, color="red", linestyle="--", label="Start ($250)")
axes[1, 1].set_title("10-Spin Cash-Out Spread (capped at $1,000)")
axes[1, 1].set_ylabel("Final Cash ($)")
axes[1, 1].grid(True, alpha=0.3)
axes[1, 1].legend()

plt.tight_layout()
plt.savefig("roulette_experiment.png", dpi=150, bbox_inches="tight")
try:
    plt.show()
except Exception:
    pass


# ## What the Results Actually Tell You
# 
# * **Everyone loses the same amount on average:** Whether you bet Red/Black or a single number, your average walk-away cash sits right around **$237** (about a **$13 loss** on $250). That’s because the two green zeros (`0` and `00`) lock in a flat **5.26% house edge** across almost every bet on the board.
# * **Your bet choice only controls the *ride*:**
#   * **Red/Black (`A_Steadiest`)** keeps your money alive—at 10 spins ($25/spin), you bust **less than 1% of the time**, and finish even or ahead **more than half the time**. The catch: you almost never double up.
#   * **Dozens/Columns (`B_Safest`)** give a balanced mix of hits and payouts. *(Tip: splitting two dozens at once covers 63% of the wheel—more frequent small wins, though a third dozen or green zero takes both bets.)*
#   * **Six-Line (`C_Fastest`)** is the sweet spot for big swings—real chance to hit $500+, but roughly **1 in 5** nights ends at $0.
#   * **Single Number (`D_Reckless`)** is pure lottery—at 10 spins you lose everything **~77% of the time**, hoping to hit that rare $900 spike.
# * **Should you bet single numbers or stack rows + dozens?**
#   * Skip single numbers if you want your bankroll to last; only toss a small side chip ($2–$5) for fun.
#   * Stacking a row and a dozen doesn't beat the casino—it just reshapes which spins break even and which ones spike.

# ## How Much to Bet Per Spin ($250 Bankroll)
# 
# | Planned Spins | Smart Bet Range / Spin | Best Spot for a Steady Night | Why |
# | :---: | :---: | :--- | :--- |
# | **1–4** | **$10 – $40** | Two Dozens split *(or Red/Black)* | Avoids dropping all $250 on one spin. |
# | **5–10** | **$10 – $25** | Red/Black or 1 Dozen | Keeps bust risk near zero over 10 spins. |
# | **11–15** | **$10 – $18** | Red/Black or 1 Dozen | Smooth ride; stretches your $250 further. |
# | **16–20** | **$5 – $12.50** | Red/Black *(table min permitting)* | Lets you play the full 20 spins comfortably. |
# 
# **Bottom line:** If you want to enjoy the table and walk away close to where you started, stick to **Red/Black or Dozens** and size your bets so one cold streak can't end your night early.

# In[ ]:




