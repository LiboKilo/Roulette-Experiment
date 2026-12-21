#!/usr/bin/env python
# coding: utf-8

# # Strategy Mapping (Keno → Roulette)
# 
#     A_Steadiest (Even-Money Outside Bets): Betting Red/Black, Odd/Even, or High/Low (18/38 win chance, 1:1 payout). Frequent small wins, lowest variance.
# 
#     B_Safest (Dozen / Column Bets): Covering 12 numbers (12/38 win chance, 2:1 payout). Slightly higher payout than even-money with moderate swings.
# 
#     C_Fastest (Corner / Six-Line Bets): Covering 6 numbers (6/38 win chance, 5:1 payout). Faster bankroll swings; fewer hits, bigger jumps.
# 
#     D_Reckless (Straight-Up Single Number): Betting 1 number (1/38 win chance, 35:1 payout). High chance of total loss, but massive upside if it connects.

# In[3]:


import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# ==========================================
# 1. CONFIGURATION
# ==========================================
np.random.seed(42)
BUDGET = 250.0
N_SIMS = 20_000
SPIN_COUNTS = [5, 10, 15, 20]
WHEEL_TYPE = "american"  # Options: "american" (38 pockets) or "european" (37 pockets)

total_pockets = 38 if WHEEL_TYPE == "american" else 37

# Strategy definitions: (numbers_covered, payout_odds_to_1)
STRATEGIES = {
    "A_Steadiest": (18, 1),   # Even-money (Red/Black, Odd/Even)
    "B_Safest":    (12, 2),   # Dozens / Columns
    "C_Fastest":   (6,  5),   # Six-line (Double Street)
    "D_Reckless":  (1, 35),   # Straight-up single number
}

# ==========================================
# 2. MONTE CARLO SIMULATION
# ==========================================
def simulate_roulette_strategy(covered, payout_mult, n_spins, budget, n_sims, pockets):
    """
    Splits total budget evenly across `n_spins` flat bets.
    Returns final bankroll array and losing-spin count array.
    """
    wager_per_spin = budget / n_spins
    win_prob = covered / pockets

    # Draw wins: 1 = win, 0 = loss
    outcomes = np.random.random((n_sims, n_spins)) < win_prob
    wins_per_sim = outcomes.sum(axis=1)
    losses_per_sim = n_spins - wins_per_sim

    # Total return = wins * (stake + profit)
    total_returns = wins_per_sim * wager_per_spin * (1 + payout_mult)
    return total_returns, losses_per_sim

records = []
sim_distributions = {}  # Store 10-spin distributions for charting

for n_spins in SPIN_COUNTS:
    for strat_name, (covered, payout_mult) in STRATEGIES.items():
        total_returns, losing_spins = simulate_roulette_strategy(
            covered, payout_mult, n_spins, BUDGET, N_SIMS, total_pockets
        )
        net_profit = total_returns - BUDGET

        if n_spins == 10:
            sim_distributions[strat_name] = total_returns

        records.append({
            "Spins": n_spins,
            "Strategy": strat_name,
            "Win_Prob_Per_Spin_%": round((covered / total_pockets) * 100, 2),
            "Break_Even_or_More_%": round((total_returns >= BUDGET).mean() * 100, 2),
            "Double_Up_%": round((total_returns >= BUDGET * 2).mean() * 100, 2),
            "Triple_Up_%": round((total_returns >= BUDGET * 3).mean() * 100, 2),
            "Total_Loss_%": round((total_returns == 0).mean() * 100, 2),
            "Avg_Final_Bankroll_$": round(total_returns.mean(), 2),
            "Avg_Net_Profit_$": round(net_profit.mean(), 2),
            "Avg_Losing_Spins": round(losing_spins.mean(), 2),
        })

summary_df = pd.DataFrame(records)
print(f"=== {WHEEL_TYPE.upper()} ROULETTE SIMULATION ({total_pockets} pockets, ${BUDGET:.0f} budget, {N_SIMS:,} runs) ===")
print(summary_df.to_string(index=False))

# ==========================================
# 3. PLAIN-ENGLISH TAKEAWAYS (10 SPINS)
# ==========================================
print("\n--- PLAIN-ENGLISH SUMMARY (10 Spins, $25/spin) ---")
df_10 = summary_df[summary_df["Spins"] == 10].set_index("Strategy")
for strat in STRATEGIES:
    row = df_10.loc[strat]
    print(
        f"{strat}: Expect to walk away with ~${row['Avg_Final_Bankroll_$']:.2f} "
        f"(about {row['Avg_Losing_Spins']:.1f} losing spins out of 10). "
        f"Break-even/profit: {row['Break_Even_or_More_%']}%, "
        f"Double up ($500+): {row['Double_Up_%']}%, "
        f"Total wipeout ($0): {row['Total_Loss_%']}%."
    )

# ==========================================
# 4. VISUALIZATIONS
# ==========================================
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle(f"{WHEEL_TYPE.title()} Roulette: $250 Budget Across 5–20 Spins ({N_SIMS:,} Sims)", fontsize=14, fontweight="bold")

# Chart 1: Break-Even / Profit Probability
for strat in STRATEGIES:
    sub = summary_df[summary_df["Strategy"] == strat]
    axes[0, 0].plot(sub["Spins"], sub["Break_Even_or_More_%"], marker="o", label=strat)
axes[0, 0].set_title("Chance to Break Even or Profit (%)")
axes[0, 0].set_xlabel("Spins per Session")
axes[0, 0].set_ylabel("Probability (%)")
axes[0, 0].grid(True, alpha=0.3)
axes[0, 0].legend()

# Chart 2: Total Loss Probability
for strat in STRATEGIES:
    sub = summary_df[summary_df["Strategy"] == strat]
    axes[0, 1].plot(sub["Spins"], sub["Total_Loss_%"], marker="s", label=strat)
axes[0, 1].set_title("Chance of Total Loss ($0) (%)")
axes[0, 1].set_xlabel("Spins per Session")
axes[0, 1].set_ylabel("Probability (%)")
axes[0, 1].grid(True, alpha=0.3)
axes[0, 1].legend()

# Chart 3: Double-Up Probability
for strat in STRATEGIES:
    sub = summary_df[summary_df["Strategy"] == strat]
    axes[1, 0].plot(sub["Spins"], sub["Double_Up_%"], marker="^", label=strat)
axes[1, 0].set_title("Chance to Double Up ($500+) (%)")
axes[1, 0].set_xlabel("Spins per Session")
axes[1, 0].set_ylabel("Probability (%)")
axes[1, 0].grid(True, alpha=0.3)
axes[1, 0].legend()

# Chart 4: Average Final Bankroll Distribution (10 Spins)
data_to_plot = [np.clip(sim_distributions[s], 0, 1000) for s in STRATEGIES]
axes[1, 1].boxplot(data_to_plot, labels=list(STRATEGIES.keys()), showmeans=True)
axes[1, 1].axhline(BUDGET, color="red", linestyle="--", label="Starting Budget ($250)")
axes[1, 1].set_title("10-Spin Final Bankroll Spread (clipped at $1,000)")
axes[1, 1].set_ylabel("Final Bankroll ($)")
axes[1, 1].grid(True, alpha=0.3)
axes[1, 1].legend()

plt.tight_layout()
plt.savefig("roulette_experiment.png", dpi=150, bbox_inches="tight")
print("\nSaved chart to roulette_experiment.png")
try:
    plt.show()
except Exception as e:
    print(f"Plot window skipped ({e}); open roulette_experiment.png to view.")


# # American Roulette Experiment Analysis ($250 Budget, 20,000 Sims)
# 
# Across every strategy and spin count in your simulation, the average walk-away bankroll clusters around **$233–$241** (mean **~$236.84**, or **-$13.16** average net loss), reflecting the flat **5.26% house edge** of a 38-pocket American wheel (`0`, `00`, `1–36`). Because expected value is essentially equal across standard bets, sector choice primarily governs **variance** (how smoothly you ride the bankroll vs. how often you bust or spike).
# 
# ---
# 
# ## 1. Stability Ranking: Most to Least Repeatable (No All-In Single Bet)
# 
# 1. **Even-Money Outside Bets (`A_Steadiest`: Red/Black, Odd/Even, High/Low)**
#    - **Coverage & Odds:** 18/38 (**47.37%** per spin), `1:1` payout.
#    - **10-Spin Behavior ($25 flat):** **0.14%** total wipeout, **55.54%** break-even or profit, **~5.3** losing spins; wipeout drops to **0.00%** at 15–20 spins.
#    - **Trade-off:** Very low double-up probability (**0.07%** at 10 spins; **0.00%** at 15–20 spins).
# 2. **Dozens / Columns (`B_Safest`: 1st/2nd/3rd 12 or 3 Columns)**
#    - **Coverage & Odds:** 12/38 (**31.58%** per spin), `2:1` payout.
#    - **10-Spin Behavior ($25 flat):** **2.26%** total wipeout, **39.17%** break-even or profit, **1.44%** double-up.
#    - **Two-Sector Split Note:** Betting equal chips on two dozens or two columns covers **24/38 (63.16%)** per spin (e.g., `$10 + $10 = $20` returns `$30` on a hit for `+$10` net; misses on the third sector or `0`/`00`).
# 3. **Six-Line / Double Street (`C_Fastest`: 6 numbers)**
#    - **Coverage & Odds:** 6/38 (**15.79%** per spin), `5:1` payout.
#    - **10-Spin Behavior ($25 flat):** **18.35%** total wipeout, **5.99%** double-up, **1.32%** triple-up.
#    - **Trade-off:** Meaningful `$500+` upside, but roughly 1 in 5 sessions hits `$0`.
# 4. **Straight-Up Single Number (`D_Reckless`: 1 number)**
#    - **Coverage & Odds:** 1/38 (**2.63%** per spin), `35:1` payout.
#    - **10-Spin Behavior ($25 flat):** **76.80%** total wipeout, **23.20%** double/triple-up (`$900` return on a hit), **~9.7** losing spins.
# 
# ---
# 
# ## 2. Should You Bet Individual Numbers?
# 
# - **For stability or preservation:** No—wipeout rates are **76.80%** at 10 spins and **58.55%** at 20 spins.
# - **For entertainment/upside:** Only as a small satellite wager (e.g., **5%–10%** of a spin's budget) alongside a primary outside bet, or when explicitly accepting a high-bust session.
# 
# ---
# 
# ## 3. Are 50/50 Bets Worth It vs. Stacking Rows/Columns?
# 
# - **"Triple" clarification:** Dozens and columns pay `2:1` (**3x total return**, `2x` net profit) at **31.58%** hit odds, versus `1:1` (**2x total return**) at **47.37%** hit odds on even-money bets.
# - **Stacking/overlapping (e.g., Column + Dozen):** Overlapping numbers pay both bets, non-overlapping hits soften losses, and misses on uncovered zones or `0`/`00` take the full spin stake.
# - **Mathematical bottom line:** Standard American Roulette bets (excluding the 5-number `0-00-1-2-3` basket) share the same **5.26%** house edge. Stacking sectors reshapes payout distribution—it does not overcome the house edge.
# 
# ---
# 
# ## 4. Sustainable Wager Guide (1–20 Spins, $250 Bankroll)
# 
# | Target Spins | Max Flat Bet (`$250 / N`) | Sustainable Range / Spin | Primary Sector Focus | Session Notes |
# | :---: | :---: | :---: | :--- | :--- |
# | **1–2** | $125.00 – $250.00 | $10 – $50 | Even-Money or 2-Dozen split | Avoid committing all $250 to one spin. |
# | **3–4** | $62.50 – $83.33 | $10 – $40 | 2-Dozen split (e.g., $10+$10 to $20+$20) | High hit frequency (63.16% coverage). |
# | **5** | $50.00 | $10 – $35 | Even-Money (`A_Steadiest`) | Cushions cold streaks vs. $50 flat (3.95% bust). |
# | **6–8** | $31.25 – $41.67 | $10 – $30 | Even-Money or 1 Dozen (`B_Safest`) | Balanced variance across mid-length runs. |
# | **9–10** | $25.00 – $27.78 | $10 – $25 | Even-Money (`A_Steadiest`) | At $25 flat: 0.14% bust, 55.54% break-even+. |
# | **11–14** | $17.86 – $22.73 | $10 – $18 | Even-Money or 1 Dozen | Tighter preservation against streaks. |
# | **15** | $16.67 | $10 – $16 | Even-Money (`A_Steadiest`) | At $16.67 flat: 0.00% bust, 41.74% break-even+. |
# | **16–19** | $13.16 – $15.63 | $5 – $13 | Even-Money (table-min dependent) | Keep unit sizing uniform. |
# | **20** | $12.50 | $5 – $12.50 | Even-Money (`A_Steadiest`) | At $12.50 flat: 0.00% bust, 49.39% break-even+. |

# # Roulette Experiment — Plain-English Summary ($250 Budget)
# 
# No matter where you put your chips on an American roulette table, the average walk-away amount is basically the same: starting with **$250**, you'll end up around **$237** on average (about a **$13** loss). The two green zeros (`0` and `00`) lock in the same casino edge on almost every bet, so your placement mostly controls **how bumpy the ride is**, not the long-term average.
# 
# ---
# 
# ## Stability Order (No All-In Bets)
# 
# | Rank | Bet Type | Typical Hit Rate | 10-Spin Feel ($25/spin) | Main Catch |
# | :---: | :--- | :---: | :--- | :--- |
# | **1** | **Red/Black, Odd/Even, High/Low** | ~47% | Almost never hits $0; often finishes near or above $250 | Rarely doubles your stack |
# | **2** | **Dozens / Columns** | ~32% | Slightly bumpier; pays 3× back on a win (bet + 2× profit) | Still mostly a grind, not a moonshot |
# | **3** | **Six-Line (6 numbers)** | ~16% | Real shot at $500+, but ~1 in 5 runs bust to $0 | Fast swings in both directions |
# | **4** | **Single Number** | ~3% | Busts ~77% of the time; huge payout if it hits | Loses most spins on average |
# 
# - **Two-dozen split tip:** Covering two dozens at once (for example, $10 + $10 = $20) wins over **63%** of the time and nets **$10** on a hit, while still losing if the third dozen or a green zero lands.
# 
# ---
# 
# ## Quick Answers
# 
# - **Single numbers:** Skip them if you want your bankroll to last. Only toss a small side chip ($2–$5) if you want a lottery sweat alongside a safer base bet.
# - **50/50 vs. stacking rows/columns:** Neither beats the house. Red/Black stretches out hits; Dozens/Columns lump payouts together. Overlapping bets (like a row plus a dozen) reshapes which spins break even or spike—it doesn't erase the house edge.
# 
# ---
# 
# ## Bet-Sizing Guide (1–20 Spins, $250 Total)
# 
# - **1–4 spins:** **$10–$40** per spin (split across two dozens for steadier hits; never drop all $250 on one spin).
# - **5–10 spins:** **$10–$25** per spin on Red/Black or one Dozen to keep bust odds very low.
# - **11–15 spins:** **$10–$18** per spin on Red/Black or a Dozen.
# - **16–20 spins:** **$5–$12.50** per spin on Red/Black (table minimums permitting) so the bankroll goes the distance.
