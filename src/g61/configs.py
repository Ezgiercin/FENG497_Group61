"""The 126 sensor configurations of the design (Pipeline notebook, section 7).

A configuration = placements + sampling rate + channel set.
7 placement subsets x 6 rates x 3 channel sets = 126.
"""

import itertools

# PAMAP2 calls the wrist sensor "hand"; the configuration ids use "wrist".
PLACEMENTS = ["hand", "chest", "ankle"]
PLACEMENT_LABEL = {"hand": "wrist", "chest": "chest", "ankle": "ankle"}

RATES = [100, 50, 25, 20, 10, 5]                      # Hz
CHANNEL_SETS = {
    "acc":          ["acc", "lin", "tilt"],
    "acc+gyro":     ["acc", "lin", "tilt", "gyro"],
    "acc+gyro+mag": ["acc", "lin", "tilt", "gyro", "mag"],
}

PLACEMENT_SUBSETS = [c for k in range(1, 4) for c in itertools.combinations(PLACEMENTS, k)]


def config_id(placements, rate, channels):
    """Build the id, e.g. 'wrist+chest+ankle|100Hz|acc+gyro+mag'."""
    return f"{'+'.join(PLACEMENT_LABEL[p] for p in placements)}|{rate}Hz|{channels}"


def build_configs():
    """Return the 126 configurations as a list of dicts (same order as the notebook)."""
    return [{"id": config_id(pl, rate, cs), "placements": list(pl), "rate": rate, "channels": cs}
            for pl in PLACEMENT_SUBSETS for rate in RATES for cs in CHANNEL_SETS]


def parse_id(cid):
    """Split an id into its parts: ('wrist+ankle', 50, 'acc+gyro')."""
    placements, rate, channels = cid.split("|")
    return placements, int(rate.removesuffix("Hz")), channels


CONFIGS = build_configs()
