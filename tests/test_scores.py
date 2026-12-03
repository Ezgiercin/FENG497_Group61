from g61.mock import mock_accuracy
from g61.scores import load_scores


def test_real_table_is_used_and_others_are_mock(tmp_path):
    acc = mock_accuracy().assign(macro_f1=0.5)          # a "real" file with a known value
    acc.to_csv(tmp_path / "accuracy.csv", index=False)
    scores, sources = load_scores(tmp_path)
    assert sources == {"accuracy": "real", "energy": "mock", "cost": "mock"}
    assert len(scores) == 126
    assert (scores.macro_f1 == 0.5).all()


def test_only_configs_with_a_result_are_kept(tmp_path):
    mock_accuracy().head(42).to_csv(tmp_path / "accuracy.csv", index=False)
    scores, _ = load_scores(tmp_path)
    assert len(scores) == 42
