"""Mock scores for developing the Pareto step and the dashboard.

THESE NUMBERS ARE NOT RESULTS. They only follow plausible trends
(more sensors -> higher F1, higher cost; higher rate -> shorter battery)
so that the software can be built before WP4, WP5 and WP7 deliver.
The columns follow the data contract in the README.
"""

import numpy as np
import pandas as pd

from .configs import CONFIGS

# Assumed F1 of each placement subset at 100 Hz with accelerometer only
_BASE_F1 = {"wrist": 0.74, "chest": 0.78, "ankle": 0.72, "wrist+chest": 0.85,
            "wrist+ankle": 0.84, "chest+ankle": 0.86, "wrist+chest+ankle": 0.90}
_CHANNEL_GAIN = {"acc": 0.0, "acc+gyro": 0.03, "acc+gyro+mag": 0.035}
_RATE_LOSS = {100: 0.0, 50: 0.0, 25: 0.005, 20: 0.01, 10: 0.03, 5: 0.08}

# Assumed currents (uA) of one sensor node; battery per node (mAh)
_BATTERY_MAH = 300


def _node_current_uA(channels, rate):
    acc = 20 + 1.2 * rate
    gyro = 400 + 4 * rate if "gyro" in channels else 0
    mag = 100 + 2 * rate if "mag" in channels else 0
    mcu = 300 + 6 * rate
    n_axes = 3 * (1 + ("gyro" in channels) + ("mag" in channels))
    radio = 50 * n_axes * rate * 16 / 1000          # 50 uA per kbit/s
    return acc + gyro + mag + mcu + radio + 5       # + sleep


# Assumed prices (EUR) of one sensor node
_NODE_COST = {"acc": 17.0, "acc+gyro": 21.0, "acc+gyro+mag": 23.0}


def mock_accuracy(seed=42):
    rng = np.random.default_rng(seed)
    rows = []
    for c in CONFIGS:
        placements = c["id"].split("|")[0]
        f1 = _BASE_F1[placements] + _CHANNEL_GAIN[c["channels"]] - _RATE_LOSS[c["rate"]]
        f1 = float(np.clip(f1 + rng.normal(0, 0.008), 0, 1))
        rows.append({"id": c["id"], "macro_f1": round(f1, 3), "f1_fold_mean": round(f1 - 0.01, 3),
                     "f1_fold_std": round(float(rng.uniform(0.03, 0.08)), 3)})
    return pd.DataFrame(rows)


def mock_energy():
    rows = []
    for c in CONFIGS:
        current = _node_current_uA(c["channels"], c["rate"])
        days = _BATTERY_MAH / (current / 1000 * 24)  # every node has its own battery
        rows.append({"id": c["id"], "battery_days": round(days, 1), "avg_current_uA": round(current)})
    return pd.DataFrame(rows)


def mock_cost():
    return pd.DataFrame([{"id": c["id"], "cost": _NODE_COST[c["channels"]] * len(c["placements"])}
                         for c in CONFIGS])
