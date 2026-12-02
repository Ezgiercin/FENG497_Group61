"""Load the three score tables and merge them on `id`.

Real results in outputs/ (accuracy.csv, energy.csv, cost.csv) are used when
they exist; a missing table is replaced by mock data and reported.
"""

from pathlib import Path

import pandas as pd

from . import mock
from .configs import parse_id
from .pareto import pareto_mask

TABLES = {"accuracy": mock.mock_accuracy, "energy": mock.mock_energy, "cost": mock.mock_cost}


def load_scores(outputs_dir="outputs"):
    """Return (scores, sources). sources says for each table whether it is 'real' or 'mock'."""
    outputs_dir = Path(outputs_dir)
    frames, sources = [], {}
    for name, make_mock in TABLES.items():
        path = outputs_dir / f"{name}.csv"
        if path.exists():
            frames.append(pd.read_csv(path)); sources[name] = "real"
        else:
            frames.append(make_mock()); sources[name] = "mock"

    scores = frames[0]
    for f in frames[1:]:
        scores = scores.merge(f, on="id", how="inner")   # keep only configs with all three scores

    parts = scores["id"].map(parse_id)
    scores["placements"] = parts.str[0]
    scores["rate"] = parts.str[1]
    scores["channels"] = parts.str[2]
    scores["n_sensors"] = scores["placements"].str.count(r"\+") + 1
    scores["pareto"] = pareto_mask(scores)
    return scores, sources
