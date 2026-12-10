from g61.profiles import PROFILES, _profile, recommend, recommendations, within_limits
from g61.scores import load_scores


def test_recommended_setup_meets_its_profile(tmp_path):
    scores, _ = load_scores(tmp_path)                  # empty folder -> all mock
    for row in recommendations(scores):
        if row["id"] is None:
            continue
        chosen = scores[scores.id == row["id"]]
        assert within_limits(chosen, PROFILES[row["profile"]]).all()


def test_one_row_per_profile(tmp_path):
    scores, _ = load_scores(tmp_path)
    assert [r["profile"] for r in recommendations(scores)] == list(PROFILES)


def test_rules_pick_cheapest_or_most_accurate(tmp_path):
    scores, _ = load_scores(tmp_path)
    assert recommend(scores, "cheapest").cost == scores.cost.min()
    assert recommend(scores, "most_accurate").macro_f1 == scores.macro_f1.max()


def test_undecided_profile_recommends_nothing_decided_one_meets_limits(tmp_path):
    scores, _ = load_scores(tmp_path)
    profiles = {"open": _profile("Open", None, "no limits yet"),
                "set": _profile("Set", None, "limits set", battery=5, f1=0.8, placements=["wrist"])}
    open_row, set_row = recommendations(scores, profiles)
    assert open_row["id"] is None
    chosen = scores[scores.id == set_row["id"]]
    assert within_limits(chosen, profiles["set"]).all()
