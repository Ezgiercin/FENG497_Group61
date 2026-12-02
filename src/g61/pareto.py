"""Pareto front of the 126 configurations (Pipeline notebook, section 13).

Configuration A dominates B if A is at least as good as B on every score
(F1 >=, battery life >=, cost <=) and strictly better on at least one.
The Pareto front is the set of configurations that no other one dominates.
"""

import numpy as np


def pareto_mask(df, maximize=("macro_f1", "battery_days"), minimize=("cost",)):
    """Boolean array: True where the row is on the Pareto front."""
    # Turn every score into "larger is better"
    X = np.column_stack([df[c].to_numpy(float) for c in maximize]
                        + [-df[c].to_numpy(float) for c in minimize])
    return np.array([not ((X >= x).all(axis=1) & (X > x).any(axis=1)).any() for x in X])


def pareto_front(df, maximize=("macro_f1", "battery_days"), minimize=("cost",)):
    """Return the rows of df that no other row dominates."""
    return df[pareto_mask(df, maximize, minimize)]
