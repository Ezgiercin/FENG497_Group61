"""User profiles, their requirements and the rule that picks one setup per profile.

Used by both the notebook (section 13) and the dashboard, so they always agree.

The limits below are PLACEHOLDERS until the group fixes them with the supervisor from the
proposal's references. Change them here only; the notebook and the dashboard follow.
"""

ALL_PLACEMENTS = ["wrist", "chest", "ankle"]
ALL_CHANNELS = ["acc", "acc+gyro", "acc+gyro+mag"]
PLACEHOLDER = "placeholder, to be set from the proposal's references"

PROFILES = {
    "Elderly monitoring": {
        "budget": 30, "battery": 14, "f1": 0.70, "min_rate": 0,
        "placements": ["wrist"], "channels": ALL_CHANNELS, "rule": "most_accurate",
        "why": "worn all day: one comfortable wrist sensor, long battery, low price",
        "sources": PLACEHOLDER,
    },
    "Fitness": {
        "budget": 25, "battery": 7, "f1": 0.75, "min_rate": 0,
        "placements": ALL_PLACEMENTS, "channels": ALL_CHANNELS, "rule": "most_accurate",
        "why": "price-sensitive consumer: affordable setup with acceptable accuracy",
        "sources": PLACEHOLDER,
    },
    "Rehabilitation": {
        "budget": 70, "battery": 3, "f1": 0.88, "min_rate": 0,
        "placements": ALL_PLACEMENTS, "channels": ALL_CHANNELS, "rule": "most_accurate",
        "why": "clinical use: highest accuracy, charged every few days",
        "sources": PLACEHOLDER,
    },
}
LIMIT_KEYS = ["budget", "battery", "f1", "min_rate", "placements", "channels"]
RULES = {
    "most_accurate": (["macro_f1", "battery_days", "cost"], [False, False, True]),
    "cheapest": (["cost", "macro_f1", "battery_days"], [True, False, False]),
}


def within_limits(scores, limits):
    """Boolean mask of the setups that meet every limit (budget None = no price limit)."""
    allowed = set(limits["placements"])
    ok = ((scores.battery_days >= limits["battery"])
          & (scores.macro_f1 >= limits["f1"])
          & (scores.rate >= limits.get("min_rate", 0))
          & scores.placements.str.split("+").map(lambda ps: set(ps) <= allowed)
          & scores.channels.isin(limits["channels"]))
    if limits.get("budget") is not None:
        ok &= scores.cost <= limits["budget"]
    return ok


def recommend(feasible, rule="most_accurate"):
    """most_accurate: highest F1 (ties: longer battery, then lower cost).
    cheapest: lowest cost (ties: higher F1, then longer battery)."""
    by, ascending = RULES[rule]
    return feasible.sort_values(by, ascending=ascending).iloc[0]


def recommendations(scores, profiles=PROFILES):
    """One row per profile: its recommended setup (None when no setup meets the limits)."""
    rows = []
    for name, p in profiles.items():
        ok = scores[within_limits(scores, p)]
        r = recommend(ok, p["rule"]) if len(ok) else None
        rows.append({"profile": name, "rule": p["rule"], "id": None if r is None else r.id,
                     "macro_f1": None if r is None else r.macro_f1,
                     "battery_days": None if r is None else r.battery_days,
                     "cost": None if r is None else r.cost,
                     "options": len(ok), "why": p["why"], "sources": p["sources"]})
    return rows
