<div align="center">

# Low-Cost Wearable for Activity Monitoring

**How many sensors, where on the body, and at what sampling rate?**

A reproducible research prototype for evaluating wearable IMU configurations for human activity recognition.

**FENG 497 · Group 61 · İzmir University of Economics**

![Python](https://img.shields.io/badge/Python-%E2%89%A53.10-3776AB?logo=python&logoColor=white)
![Framework](https://img.shields.io/badge/ML-scikit--learn-F7931E?logo=scikitlearn&logoColor=white)
![Dashboard](https://img.shields.io/badge/Dashboard-Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![Status](https://img.shields.io/badge/Status-Research%20prototype-6C757D)

[Overview](#overview) · [Methodology](#methodology) · [Initial results](#initial-results) · [Quick start](#quick-start) · [Dashboard](#interactive-dashboard) · [Repository structure](#repository-structure)

</div>

---

## Overview

Wearable activity recognition can involve trade-offs between classification performance, battery life, hardware cost, and the number of devices worn by a person.

This project investigates whether a **smaller, lower-power sensor configuration** can recognize daily activities nearly as well as a full three-IMU setup. We evaluate configurations derived from the [PAMAP2 Physical Activity Monitoring dataset](https://archive.ics.uci.edu/dataset/231/pamap2+physical+activity+monitoring), which includes measurements from IMUs worn on the wrist, chest, and ankle.

Our system evaluates three objectives:

| Objective | Metric | Work package |
| --- | --- | --- |
| Activity recognition | Random Forest, person-independent macro F1 | WP5 |
| Battery life | Estimated operating days, based on sensor-component current consumption | WP4 |
| Hardware affordability | Estimated cost per wearable kit | WP7 |

The long-term goal is to identify **Pareto-efficient trade-offs** and recommend configurations for elderly monitoring and fitness use cases. Patient profiles (rehabilitation, neurological disorders) are not offered: PAMAP2 contains healthy subjects only, so their accuracy would be overestimated. These recommendations require all three objective tables; preliminary dashboard values must not be interpreted as final research findings.

## Study design

| Dimension | Values |
| --- | --- |
| Body locations | Wrist, chest, ankle |
| Location combinations | 7 non-empty subsets |
| Sampling frequencies | 100, 50, 25, 20, 10, 5 Hz |
| Sensor channel sets | Accelerometer; accelerometer + gyroscope; accelerometer + gyroscope + magnetometer |
| Total configurations | **7 × 6 × 3 = 126** |
| Dataset | PAMAP2, nine participants |
| Primary evaluation | 8 person-held-out folds (subjects 101–108 individually held out; subject 109 in training) |

The `acc` configuration also uses derived linear-acceleration and tilt features computed from acceleration measurements; it is not limited to the raw acceleration channels.

## Methodology

```mermaid
flowchart TD
    A["PAMAP2 IMU recordings"] --> B["Cleaning and interpolation"]
    B --> C["Sensor fusion"]
    C --> D["4-second windows, 50% overlap"]
    D --> E["Feature extraction at six rates"]
    E --> F["126 sensor configurations"]
    F --> G["Random Forest + person-held-out evaluation"]
    G --> H["accuracy.csv · WP5"]
    I["Datasheet-based energy model · WP4"] --> J["energy.csv"]
    K["Parts and pricing · WP7"] --> L["cost.csv"]
    H --> M["Join by configuration ID"]
    J --> M
    L --> M
    M --> N["Pareto analysis"]
    N --> O["Streamlit dashboard · WP6"]
```

### Classification and evaluation (WP5)

1. Clean the PAMAP2 sensor channels and generate the required derived features.
2. Segment the data into **4-second windows with 50% overlap**.
3. Extract fixed-length numerical features for each sampling frequency and channel selection.
4. Train a **30-tree Random Forest** for each configuration and evaluation fold.
5. Evaluate on a participant not included in that fold's training data. Fit missing-feature imputation using **training data only**, then apply it to the held-out participant.
6. Report pooled macro F1 and the mean and standard deviation of fold-level macro F1 scores.

**Evaluation detail:** The current notebook uses eight person-held-out folds, testing subjects **101–108** in turn. Subject **109 is included in training** but is not used as an independent test fold. This is a subject-independent evaluation, but it is not the full nine-fold LOSO protocol.

### Initial results

The following is the **initial reference configuration**, not a claim that it is optimal:

| Configuration | Pooled macro F1 | Mean fold macro F1 | Fold standard deviation |
| --- | ---: | ---: | ---: |
| Wrist + chest + ankle · 100 Hz · Acc + Gyro + Mag | **0.9094** | 0.9014 | 0.0723 |

The WP5 experiment has been run across all **126 configurations**. The complete table is tracked in [`results/accuracy.csv`](results/accuracy.csv). WP4 battery-life estimates for all 126 configurations are in [`results/energy.csv`](results/energy.csv) (with a conservative–optimistic range); WP7 one-unit kit costs (TRY) are in [`results/cost.csv`](results/cost.csv). Results should be reviewed together with energy and cost estimates before making design recommendations.

> **Metric note:** A macro F1 of 0.9094 does **not** mean 90.94% accuracy. Macro F1 gives equal importance to the activity classes when averaging their F1 scores.

## Quick start

**Requirements:** Python 3.10 or newer, Git, and the Python dependencies listed in `requirements.txt`.

```bash
git clone https://github.com/Ezgiercin/FENG497_Group61.git
cd FENG497_Group61

python3 -m venv .venv
source .venv/bin/activate  # macOS / Linux

python -m pip install -r requirements.txt
python -m pip install -e .
```

For Windows, activate the environment with `.venv\Scripts\activate` instead.

### Run the tests

```bash
python -m pytest -q
```

### Launch the interactive dashboard

```bash
streamlit run dashboard/app.py
```

The dashboard looks for `accuracy.csv`, `energy.csv`, and `cost.csv` first in `results/` (final tables, tracked in Git) and then in `outputs/` (generated by the notebook, not tracked). **If a score table is missing, it uses explicitly labeled mock values** so that the interface can still be explored; a banner shows which tables are real and which are mock. Mock scores are for demonstration only; do not use them as measured performance, cost, or battery-life results.

### Reproduce the sensor experiments

Open [`notebooks/FENG497_G61_Full_Pipeline.ipynb`](notebooks/FENG497_G61_Full_Pipeline.ipynb) and choose **Run all** (a few minutes, plus the PAMAP2 download on the first run; works locally and on Colab).

- On the first run the notebook downloads PAMAP2 from the [UCI dataset page](https://archive.ics.uci.edu/dataset/231/pamap2+physical+activity+monitoring) into `data/` (or set `PAMAP2_DIR` to an existing copy).
- WP5 is not re-run: the notebook loads `results/accuracy.csv`. Set `RECOMPUTE_ACCURACY = True` in §0 to repeat all 126 evaluations (several hours, resumable; output in `outputs/accuracy.csv`; copy it to `results/` once reviewed).
- WP4 and WP7 sections are skipped until their code or tables exist; §13 then uses labelled mock values.
- Figures are saved to `outputs/figures/`, the per-profile recommendations to `outputs/recommendations.csv`.

The supervisor's base notebook (`FENG497_G61_Pipeline.ipynb`) is kept unchanged for reference.

## Output data contract

The dashboard combines the three work-package outputs by the **same configuration `id`**, e.g. `wrist+chest+ankle|100Hz|acc+gyro+mag`.

| File | Required fields | Meaning |
| --- | --- | --- |
| `accuracy.csv` | `id`, `macro_f1` | WP5: pooled macro F1 per configuration (optional: `f1_fold_mean`, `f1_fold_std`) |
| `energy.csv` | `id`, `battery_days` | WP4: estimated battery life (optional: `battery_days_conservative`, `battery_days_optimistic`) |
| `cost.csv` | `id`, `cost` (optional `cost_usd`, `cost_tr_module`) | WP7: one-unit kit price in TRY (custom PCB build; 1 USD = 51.28 ₺, 16 Dec 2026) |

Generated data and downloaded PAMAP2 files are **excluded from Git** via `.gitignore`. Final, reviewed score tables are kept in `results/`.

## Interactive dashboard

The [Streamlit dashboard](dashboard/app.py) allows users to explore sensor configurations under constraints such as maximum budget, minimum battery life, minimum macro F1, accepted body placements, and available sensor channels.

It visualizes the accuracy–battery–cost trade-off and highlights **Pareto-optimal** configurations: setups for which no alternative is at least as good on all three criteria and strictly better on at least one.

A permanent screenshot and a deployed demo link can be added when the jury-facing interface and deployment have been finalized.

## Repository structure

```text
FENG497_Group61/
├── dashboard/
│   └── app.py                 # Streamlit application
├── src/g61/
│   ├── configs.py             # Generate and parse the 126 configurations
│   ├── scores.py              # Read real/mock tables and join by config ID
│   ├── pareto.py              # Identify non-dominated configurations
│   ├── profiles.py            # User profiles and the recommendation rule
│   └── mock.py                # Clearly labeled demonstration data
├── notebooks/                # Supervisor notebooks and WP experiments
├── tests/                    # Automated Python tests
├── data/                     # Local PAMAP2 input (not committed)
├── outputs/                  # Generated CSVs and plots (not committed)
├── results/                  # Final score tables, e.g. accuracy.csv (committed)
├── requirements.txt
├── pyproject.toml
└── README.md
```

## Collaboration and contributions

- Create a feature branch for each work package or improvement; **do not push directly to `main`**.
- Open a pull request and request another team member's review before merging.
- Work on copies of the original notebooks rather than editing the supervisor's source notebooks.
- Keep generated outputs and raw dataset files out of Git; document how to regenerate them.
- Clearly separate **measured results** from **simulated/mock values** in code, figures, and presentations.

## Dataset and attribution

Reiss, A. (2012). *PAMAP2 Physical Activity Monitoring*. UCI Machine Learning Repository. [https://doi.org/10.24432/C5NW2H](https://doi.org/10.24432/C5NW2H).

**Project:** FENG 497 — Group 61, İzmir University of Economics  
**Supervisor:** Asst. Prof. Dr. Masoud Abedinifar

---

*Research prototype under active development. Battery-life, price, and final user-specific recommendations will be finalized after WP4, WP5, and WP7 results have been integrated and checked.*
