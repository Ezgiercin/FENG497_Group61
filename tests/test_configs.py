from g61.configs import CONFIGS, parse_id


def test_126_unique_configs():
    ids = [c["id"] for c in CONFIGS]
    assert len(ids) == 126
    assert len(set(ids)) == 126


def test_id_format():
    assert CONFIGS[0]["id"] == "wrist|100Hz|acc"
    assert "wrist+chest+ankle|100Hz|acc+gyro+mag" in {c["id"] for c in CONFIGS}
    assert parse_id("wrist+ankle|50Hz|acc+gyro") == ("wrist+ankle", 50, "acc+gyro")
