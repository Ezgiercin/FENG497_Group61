"""User profiles, their requirements and the rule that picks one setup per profile.

Used by both the notebook (section 13) and the dashboard, so they always agree.

The limits of every profile are NOT DECIDED yet: they will be set from the proposal's references
together with the supervisor. To set them, pass the limits to _profile below, e.g.
    _profile("Fitness", None, "...", budget=25, battery=7, f1=0.75)
A profile without limits recommends nothing and leaves the dashboard filters open.
"""

ALL_PLACEMENTS = ["wrist", "chest", "ankle"]
ALL_CHANNELS = ["acc", "acc+gyro", "acc+gyro+mag"]
UNDECIDED = "to be decided from the proposal's references"


def _profile(group, variant, why, budget=None, battery=None, f1=None, min_rate=None,
             placements=None, rule="most_accurate", sources=UNDECIDED):
    """One profile. Limits left as None are open (no limit); decided = at least one limit is set."""
    decided = any(v is not None for v in (budget, battery, f1, min_rate, placements))
    return {"group": group, "variant": variant, "why": why, "decided": decided,
            "budget": budget, "battery": battery or 0, "f1": f1 or 0.0, "min_rate": min_rate or 0,
            "placements": placements or ALL_PLACEMENTS, "channels": ALL_CHANNELS,
            "rule": rule, "sources": sources}


# One entry per selectable profile. A group with several entries has sub-options
# (e.g. Rehabilitation: free-living / supervised); "variant" is None for a group without them.
PROFILES = {
    "Elderly monitoring": _profile(
        "Elderly monitoring", None, "worn all day at home by an older adult"),
    "Fitness": _profile(
        "Fitness", None, "a consumer tracking their own exercise"),
    "Rehabilitation · free-living": _profile(
        "Rehabilitation", "Free-living (at home, unsupervised)",
        "the patient wears it alone at home during daily life"),
    "Rehabilitation · supervised": _profile(
        "Rehabilitation", "Supervised (clinic or with a therapist)",
        "a therapist or caregiver puts it on during sessions"),
    "Neurological · multiple sclerosis": _profile(
        "Neurological disorders", "Multiple sclerosis (MS)",
        "walking and activity tracked over days at home"),
    "Neurological · Parkinson's disease": _profile(
        "Neurological disorders", "Parkinson's disease",
        "walking and daily activity tracked at home"),
    "Neurological · stroke": _profile(
        "Neurological disorders", "Stroke (after discharge)",
        "use of the affected arm and walking tracked at home"),
}
# The question asked when a group has sub-options
GROUP_QUESTION = {"Rehabilitation": "Where is it used?", "Neurological disorders": "Condition"}


def profile_groups(profiles=PROFILES):
    """Group name -> its profile keys, in order (one key when the group has no sub-options)."""
    groups = {}
    for key, p in profiles.items():
        groups.setdefault(p["group"], []).append(key)
    return groups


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
        ok = scores[within_limits(scores, p)] if p["decided"] else scores.iloc[:0]
        r = recommend(ok, p["rule"]) if len(ok) else None
        rows.append({"profile": name, "group": p["group"], "variant": p["variant"],
                     "rule": p["rule"], "id": None if r is None else r.id,
                     "macro_f1": None if r is None else r.macro_f1,
                     "battery_days": None if r is None else r.battery_days,
                     "cost": None if r is None else r.cost,
                     "options": len(ok) if p["decided"] else None,
                     "why": p["why"], "sources": p["sources"]})
    return rows
