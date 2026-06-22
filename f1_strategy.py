# -*- coding: utf-8 -*-
"""
F1 Race Strategy Analysis
-------------------------
Problem: pit strategy (when to stop, which tyres) decides races. A wrong call costs
positions worth millions. This models tyre degradation from lap data and quantifies the
optimal strategy (1-stop vs 2-stop) and the 'undercut' advantage.

Synthetic but physically grounded: each tyre compound has a base pace and a per-lap
degradation rate; pitting costs ~22s. The same analysis runs on real telemetry
(e.g. the FastF1 library) by swapping the data source.
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

os.makedirs("docs", exist_ok=True)
rng = np.random.default_rng(10)

RACE_LAPS = 56
PIT_LOSS = 22.0          # seconds lost in pit lane
BASE_PACE = 90.0         # seconds, fresh-medium reference lap

# compound: (pace offset vs reference, degradation s/lap, cliff lap)
COMPOUNDS = {
    "Soft":   (-0.8, 0.11, 18),
    "Medium": (0.0,  0.06, 30),
    "Hard":   (0.7,  0.035, 45),
}


def lap_time(compound, tyre_age, fuel_laps_left):
    offset, deg, cliff = COMPOUNDS[compound]
    t = BASE_PACE + offset + deg * tyre_age
    if tyre_age > cliff:                       # performance 'cliff'
        t += 0.25 * (tyre_age - cliff)
    t -= 0.018 * fuel_laps_left                # car lighter as fuel burns
    return t


def simulate(stints):
    """stints = list of (compound, n_laps). Returns total race time + per-lap log."""
    total, laps, lap_no = 0.0, [], 0
    for i, (comp, n) in enumerate(stints):
        for age in range(n):
            lap_no += 1
            t = lap_time(comp, age, RACE_LAPS - lap_no) + rng.normal(0, 0.15)
            total += t
            laps.append((lap_no, comp, age, round(t, 3)))
        if i < len(stints) - 1:
            total += PIT_LOSS
    return total, pd.DataFrame(laps, columns=["lap", "compound", "tyre_age", "lap_time_s"])


# ---- 1) Degradation curves (the core insight) ----
fig, ax = plt.subplots(figsize=(8, 4.5))
for comp in COMPOUNDS:
    ages = np.arange(0, 40)
    ax.plot(ages, [lap_time(comp, a, 25) for a in ages], label=comp, linewidth=2)
ax.set(xlabel="Tyre age (laps)", ylabel="Lap time (s)", title="Tyre degradation by compound")
ax.legend(); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig("docs/degradation_curves.png", dpi=110); plt.close(fig)

# ---- 2) Strategy comparison ----
strategies = {
    "1-stop: M(28)+H(28)":      [("Medium", 28), ("Hard", 28)],
    "1-stop: S(18)+H(38)":      [("Soft", 18), ("Hard", 38)],
    "2-stop: S(18)+M(19)+M(19)":[("Soft", 18), ("Medium", 19), ("Medium", 19)],
    "2-stop: M(20)+M(20)+S(16)":[("Medium", 20), ("Medium", 20), ("Soft", 16)],
}
results = {name: simulate(s)[0] for name, s in strategies.items()}
best = min(results, key=results.get)

fig, ax = plt.subplots(figsize=(8, 4.5))
names = list(results)
times = [results[n] for n in names]
colors = ["#2ca02c" if n == best else "#1f77b4" for n in names]
ax.barh(names, [t - min(times) for t in times], color=colors)
ax.set(xlabel="Time lost vs best strategy (s)", title="Race strategy comparison (lower = better)")
for i, t in enumerate(times):
    ax.text((t - min(times)) + 0.1, i, f"+{t-min(times):.1f}s", va="center", fontsize=9)
ax.grid(alpha=0.3, axis="x"); fig.tight_layout()
fig.savefig("docs/strategy_comparison.png", dpi=110); plt.close(fig)

# ---- 3) Undercut quantification ----
# Two cars equal; one pits 1 lap earlier onto fresh tyres -> time gained on the out-lap.
def undercut_gain(lap_to_pit):
    old_tyre = lap_time("Medium", lap_to_pit, RACE_LAPS - lap_to_pit)      # stay out 1 more lap
    new_tyre = lap_time("Soft", 0, RACE_LAPS - lap_to_pit)                 # fresh softs
    return old_tyre - new_tyre

print("F1 STRATEGY ANALYSIS")
print("-" * 50)
print("Strategy total race times:")
for n in sorted(results, key=results.get):
    print(f"  {n:<28} {results[n]:8.1f}s   (+{results[n]-min(times):.1f})")
print(f"\nOptimal strategy: {best}")
print(f"Undercut gain (fresh softs vs 1 lap older mediums): {undercut_gain(20):.2f}s/lap")
print("\nSaved: docs/degradation_curves.png, docs/strategy_comparison.png")
