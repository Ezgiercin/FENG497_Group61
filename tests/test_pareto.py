import pandas as pd

from g61.pareto import pareto_front


def test_dominated_row_is_removed():
    df = pd.DataFrame({
        "id":           ["cheap", "accurate", "balanced", "bad"],
        "macro_f1":     [0.70,    0.92,       0.80,       0.75],
        "battery_days": [30,      4,          12,         5],
        "cost":         [15,      60,         20,         25],
    })
    front = pareto_front(df)
    # "bad" is beaten by "balanced" on all three scores
    assert set(front["id"]) == {"cheap", "accurate", "balanced"}


def test_identical_rows_both_stay():
    df = pd.DataFrame({"id": ["a", "b"], "macro_f1": [0.8, 0.8],
                       "battery_days": [10, 10], "cost": [20, 20]})
    assert len(pareto_front(df)) == 2
