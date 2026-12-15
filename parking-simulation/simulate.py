"""Discrete-time simulation of a day at the parking lot.

Each time step (one minute) new cars arrive (Poisson), and parked cars leave
with a fixed probability (so stays are geometric, mean = 1 / leave_prob minutes).
Each arriving car is premium with probability ``premium_share``.
Cars that find their slot type full are turned away and counted as rejected.

The output is a tidy DataFrame with one row per time step, which is then used
to compare the two premium allocation strategies.

    python simulate.py            # prints a strategy comparison
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from parking_lot import ParkingFullError, ParkingLot, SlotType


def run_simulation(steps: int = 600, arrival_rate: float = 0.6, leave_prob: float = 0.02,
                   premium_share: float = 0.3, premium_strategy: str = "round_robin",
                   seed: int = 42, **lot_kwargs) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    lot = ParkingLot(premium_strategy=premium_strategy, **lot_kwargs)
    rows = []
    rejected = {SlotType.STANDARD: 0, SlotType.PREMIUM: 0}

    for t in range(steps):
        # departures first, so a slot freed this minute can be reused
        leaving = [cid for cid in lot.tickets if rng.random() < leave_prob]
        for cid in leaving:
            lot.leave(cid)

        for _ in range(rng.poisson(arrival_rate)):
            kind = SlotType.PREMIUM if rng.random() < premium_share else SlotType.STANDARD
            try:
                lot.park(kind)
            except ParkingFullError:
                rejected[kind] += 1

        s = lot.stats()
        zones = lot.zone_occupancy()
        rows.append({
            "minute": t,
            "standard_used": s["standard_total"] - s["standard_free"],
            "premium_used": s["premium_total"] - s["premium_free"],
            "occupancy_pct": 100 * s["parked"] / s["capacity"],
            "zone_spread": int(zones.max() - zones.min()),  # 0 = perfectly balanced zones
            "rejected_standard": rejected[SlotType.STANDARD],
            "rejected_premium": rejected[SlotType.PREMIUM],
            "departures": len(leaving),
        })
    return pd.DataFrame(rows)


def compare_strategies(**kwargs) -> pd.DataFrame:
    """Run the same arrival pattern (same seed) under both premium strategies."""
    summary = []
    for strategy in ("round_robin", "first_free"):
        df = run_simulation(premium_strategy=strategy, **kwargs)
        summary.append({
            "strategy": strategy,
            "avg_occupancy_pct": round(df["occupancy_pct"].mean(), 1),
            "peak_occupancy_pct": round(df["occupancy_pct"].max(), 1),
            "avg_zone_spread": round(df["zone_spread"].mean(), 2),
            "rejected_standard": int(df["rejected_standard"].iloc[-1]),
            "rejected_premium": int(df["rejected_premium"].iloc[-1]),
        })
    return pd.DataFrame(summary).set_index("strategy")


if __name__ == "__main__":
    print(compare_strategies().to_string())
