# F1 Race Strategy Analysis — Tyre Degradation & Optimal Pit Strategy

A small model that solves a genuinely high-stakes problem: **when should an F1 car pit,
and on which tyres?** A wrong call loses track position worth millions. This quantifies
tyre degradation per compound, compares full race strategies, and measures the
**undercut** advantage — turning a gut-feel decision into a data-backed one.

> **Why it matters / what it demonstrates:** the analyst skill on show is taking a messy,
> time-series operational problem and reducing it to a clear, defensible recommendation
> with numbers behind it — exactly what business stakeholders want from a data analyst.

## The problem in one line
Soft tyres are fast but degrade quickly; hard tyres are slow but durable; each pit stop
costs ~22s. The optimal strategy minimises **total race time** across all trade-offs.

## What the analysis shows
**1. Tyre degradation by compound** — the core insight driving every decision:

![Tyre degradation curves](docs/degradation_curves.png)

**2. Strategy comparison** — total race time for four realistic strategies:

![Strategy comparison](docs/strategy_comparison.png)

## Result (this run)
| Strategy | Total time | vs best |
|----------|-----------|---------|
| **2-stop: Soft(18)+Med(19)+Med(19)** | **5076.9s** | **best** |
| 2-stop: Med(20)+Med(20)+Soft(16) | 5077.3s | +0.4s |
| 1-stop: Soft(18)+Hard(38) | 5086.8s | +9.9s |
| 1-stop: Med(28)+Hard(28) | 5088.1s | +11.2s |

- **The 2-stop strategy wins by ~10s** despite an extra pit stop — fresher tyres more than
  pay back the 22s pit loss.
- **Undercut quantified:** pitting one lap early onto fresh softs gains **~2.0s** on the
  out-lap — the margin that decides on-track battles.

## Knowledge & functions demonstrated
- **pandas / NumPy** for vectorised lap-time modelling
- **Time-series / degradation modelling** (linear deg + performance "cliff" + fuel effect)
- **Optimisation framing** (compare discrete strategies on a single objective)
- **matplotlib** storytelling charts
- Clean separation of *model* (`lap_time`), *simulation* (`simulate`), and *insight*

## Run it
```bash
pip install -r requirements.txt
python f1_strategy.py        # prints results, writes charts to docs/
```

## Scaling to real data
Swap the synthetic generator for the [FastF1](https://docs.fastf1.dev/) library to pull
real lap/telemetry data for any Grand Prix — the degradation and strategy logic is unchanged.
