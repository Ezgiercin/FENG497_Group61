from g61.profiles import PROFILES, recommend, recommendations, within_limits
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
