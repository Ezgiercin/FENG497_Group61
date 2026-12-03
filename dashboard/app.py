"""WP6 dashboard: find the best sensor setup for a budget and battery life.

Run from the repository root:
    streamlit run dashboard/app.py
"""

import math
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from g61.pareto import pareto_mask
from g61.scores import load_scores

ROOT = Path(__file__).resolve().parents[1]
CHANNEL_NAMES = {"acc": "accelerometer", "acc+gyro": "accelerometer + gyroscope",
                 "acc+gyro+mag": "accelerometer + gyroscope + magnetometer"}
ALL_PLACEMENTS = ["wrist", "chest", "ankle"]
ALL_CHANNELS = list(CHANNEL_NAMES)
TABLE_LABELS = {"accuracy": "accuracy (WP5)", "energy": "battery life (WP4)", "cost": "cost (WP7)"}

# Limits for each user profile. PLACEHOLDERS until the group fixes them (WP7 / literature).
PROFILES = {
    "Elderly monitoring": {"budget": 30, "battery": 14, "f1": 0.70,
                           "placements": ["wrist"], "channels": ALL_CHANNELS,
                           "why": "worn all day: one comfortable wrist sensor, long battery, low price"},
    "Fitness": {"budget": 25, "battery": 7, "f1": 0.75,
                "placements": ALL_PLACEMENTS, "channels": ALL_CHANNELS,
                "why": "price-sensitive consumer: cheapest setup with acceptable accuracy"},
    "Rehabilitation": {"budget": 70, "battery": 3, "f1": 0.88,
                       "placements": ALL_PLACEMENTS, "channels": ALL_CHANNELS,
                       "why": "clinical use: highest accuracy, charged every few days"},
}
LIMIT_KEYS = ["budget", "battery", "f1", "placements", "channels"]

# Colours (reference data-viz palette)
COST_SCALE = ["#84b9f3", "#519ced", "#257de0", "#1b64be", "#0e3d7e"]  # cheap -> expensive
ACCENT = "#f47230"
MUTED = "#9c9c9c"

st.set_page_config(page_title="Sensor Setup Finder", page_icon="⌚", layout="wide")


@st.cache_data
def get_scores():
    return load_scores(ROOT / "results", ROOT / "outputs")


def within_limits(scores, limits):
    """Boolean mask of the setups that meet every limit."""
    allowed = set(limits["placements"])
    return ((scores.cost <= limits["budget"])
            & (scores.battery_days >= limits["battery"])
            & (scores.macro_f1 >= limits["f1"])
            & scores.placements.str.split("+").map(lambda ps: set(ps) <= allowed)
            & scores.channels.isin(limits["channels"]))


def recommend(feasible):
    """The most accurate setup; ties go to longer battery, then lower cost."""
    return feasible.sort_values(["macro_f1", "battery_days", "cost"],
                                ascending=[False, False, True]).iloc[0]


def describe(row):
    return f"{' + '.join(row.placements.split('+'))} · {row.rate} Hz · {CHANNEL_NAMES[row.channels]}"


scores, sources = get_scores()
BUDGET_MAX = math.ceil(scores.cost.max())
BATTERY_MAX = math.ceil(scores.battery_days.max())

# ---------------------------------------------------------------- sidebar
defaults = {"budget": BUDGET_MAX, "battery": 0, "f1": 0.60,
            "placements": ALL_PLACEMENTS, "channels": ALL_CHANNELS}
for key, value in defaults.items():
    st.session_state.setdefault(key, value)


def apply_profile():
    preset = PROFILES.get(st.session_state.profile)
    if preset:
        for key in LIMIT_KEYS:
            st.session_state[key] = preset[key]


with st.sidebar:
    st.header("Your needs")
    st.radio("User profile", ["Custom", *PROFILES], key="profile", on_change=apply_profile,
             help="A profile fills in the limits below. Change any of them to explore.")
    st.slider("Maximum budget per kit (€)", 0, BUDGET_MAX, key="budget")
    st.slider("Minimum battery life (days)", 0, BATTERY_MAX, key="battery")
    st.slider("Minimum accuracy (macro F1)", 0.50, 1.00, step=0.01, key="f1")
    st.multiselect("Body positions the user accepts", ALL_PLACEMENTS, key="placements")
    st.multiselect("Sensor types", ALL_CHANNELS, key="channels",
                   format_func=lambda c: CHANNEL_NAMES[c])

# ---------------------------------------------------------------- filter
limits = {k: st.session_state[k] for k in LIMIT_KEYS}
scores["feasible"] = within_limits(scores, limits)
feasible = scores[scores.feasible].copy()
if len(feasible):
    feasible["best_tradeoff"] = pareto_mask(feasible)
    best = recommend(feasible)

# ---------------------------------------------------------------- header
st.title("Sensor Setup Finder")
st.caption("FENG 497 · Group 61 — How many sensors, where, and how fast? "
           f"{len(scores)} configurations scored on accuracy, battery life and cost.")

real = [TABLE_LABELS[n] for n, kind in sources.items() if kind == "real"]
mock = [TABLE_LABELS[n] for n, kind in sources.items() if kind == "mock"]
if mock:
    st.warning(f"**Demo data for {', '.join(mock)}:** placeholders until the results are ready, "
               "not project results." + (f" Real results: {', '.join(real)}." if real else ""),
               icon="⚠️")

# ---------------------------------------------------------------- recommendation
if not len(feasible):
    st.error("No configuration meets all your limits. Raise the budget or lower the battery "
             "or accuracy requirement.")
else:
    with st.container(border=True):
        st.subheader("Recommended setup")
        st.markdown(f"**{describe(best)}**")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Accuracy (macro F1)", f"{best.macro_f1:.2f}")
        c2.metric("Battery life", f"{best.battery_days:.0f} days")
        c3.metric("Cost per kit", f"€{best.cost:.0f}")
        c4.metric("Setups within your limits", f"{len(feasible)} / {len(scores)}")
        st.caption("The most accurate setup within your limits. "
                   f"{int(feasible.best_tradeoff.sum())} of them are best trade-offs "
                   "(no other setup in your range is better on all three scores).")

# ---------------------------------------------------------------- tabs
tab_chart, tab_profiles, tab_table, tab_about = st.tabs(
    ["Trade-off chart", "By user profile", "All setups", "How it works"])

with tab_chart:
    fig = go.Figure()
    out = scores[~scores.feasible]
    hover = ("<b>%{customdata[0]}</b><br>F1 %{y:.2f} · %{x:.0f} days · €%{customdata[1]:.0f}"
             "<extra></extra>")
    fig.add_trace(go.Scatter(
        x=out.battery_days, y=out.macro_f1, mode="markers", name="Outside your limits",
        marker=dict(size=8, color=MUTED, opacity=0.3),
        customdata=out[["id", "cost"]], hovertemplate=hover))
    if len(feasible):
        fig.add_trace(go.Scatter(
            x=feasible.battery_days, y=feasible.macro_f1, mode="markers", name="Within your limits",
            marker=dict(size=10, color=feasible.cost, colorscale=COST_SCALE,
                        cmin=scores.cost.min(), cmax=scores.cost.max(),
                        colorbar=dict(title="Cost (€)", thickness=12),
                        line=dict(width=2, color="rgba(255,255,255,0.9)")),
            customdata=feasible[["id", "cost"]], hovertemplate=hover))
        front = feasible[feasible.best_tradeoff]
        fig.add_trace(go.Scatter(
            x=front.battery_days, y=front.macro_f1, mode="markers", name="Best trade-offs (Pareto)",
            marker=dict(size=17, symbol="circle-open", color=ACCENT, line=dict(width=2)),
            hoverinfo="skip"))
        fig.add_trace(go.Scatter(
            x=[best.battery_days], y=[best.macro_f1], mode="markers+text", name="Recommended",
            marker=dict(size=18, symbol="star", color=ACCENT, line=dict(width=2, color="white")),
            text=["Recommended"], textposition="top center",
            customdata=[[best.id, best.cost]], hovertemplate=hover))
    fig.update_layout(
        height=480, margin=dict(l=10, r=10, t=30, b=10),
        xaxis_title="Battery life (days) →  longer is better",
        yaxis_title="Accuracy (macro F1) →  higher is better",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
    st.plotly_chart(fig, width="stretch", theme="streamlit")
    st.caption("Each dot is one sensor setup. Darker blue = more expensive. "
               "Orange rings mark the best trade-offs within your limits: "
               "no other setup in your range beats them on accuracy, battery and cost at once.")

with tab_profiles:
    rows = []
    for name, p in PROFILES.items():
        fp = scores[within_limits(scores, p)]
        r = recommend(fp) if len(fp) else None
        rows.append({
            "Profile": name,
            "Limits": (f"≤ €{p['budget']}, ≥ {p['battery']} days, F1 ≥ {p['f1']:.2f}, "
                       f"{' / '.join(p['placements'])}"),
            "Recommended setup": describe(r) if r is not None else "none meets the limits",
            "F1": r.macro_f1 if r is not None else None,
            "Battery (days)": r.battery_days if r is not None else None,
            "Cost (€)": r.cost if r is not None else None,
            "Options": len(fp),
            "Why these limits": p["why"],
        })
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch", column_config={
        "F1": st.column_config.NumberColumn(format="%.2f"),
        "Battery (days)": st.column_config.NumberColumn(format="%.0f"),
        "Cost (€)": st.column_config.NumberColumn(format="%.0f"),
        "Options": st.column_config.NumberColumn("Setups that qualify"),
    })
    st.caption("One recommendation per user profile: the most accurate setup that meets the "
               "profile's limits. The limits are placeholders until the group agrees on them.")

with tab_table:
    table = scores.sort_values("macro_f1", ascending=False)[
        ["id", "macro_f1", "battery_days", "cost", "pareto", "feasible"]]
    st.dataframe(table, hide_index=True, width="stretch", column_config={
        "id": "Setup",
        "macro_f1": st.column_config.NumberColumn("Accuracy (F1)", format="%.2f"),
        "battery_days": st.column_config.NumberColumn("Battery (days)", format="%.1f"),
        "cost": st.column_config.NumberColumn("Cost (€)", format="%.0f"),
        "pareto": st.column_config.CheckboxColumn("Pareto-optimal (all 126)"),
        "feasible": st.column_config.CheckboxColumn("Within your limits"),
    })
    st.download_button("Download as CSV", table.to_csv(index=False), "scores.csv", "text/csv")

with tab_about:
    st.markdown("""
**Data:** PAMAP2 — 9 people wearing sensors on the wrist, chest and ankle, 12 daily activities.

**126 setups** = 7 body-position combinations × 6 sampling rates (100 → 5 Hz) × 3 sensor types.

| Score | Meaning | Work package |
|---|---|---|
| Accuracy | macro F1 of a Random Forest, tested on people it has never seen | WP5 |
| Battery life | days, from a power model built on component datasheets | WP4 |
| Cost | hardware cost of one kit | WP7 |

**Pareto-optimal:** no other setup is at least as good on all three scores and better on one.
""")
