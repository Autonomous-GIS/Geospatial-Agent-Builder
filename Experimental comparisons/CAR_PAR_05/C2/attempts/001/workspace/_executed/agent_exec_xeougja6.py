from pathlib import Path
import os
ws=Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Reproducible King County tract poverty choropleths.

Inputs: AGENT_DATA_DIR/tracts_wa.gpkg and acs_wa.csv
Outputs: map_a.png (quantiles), map_b.png (natural breaks), map_data.csv,
         decision_note.md in AGENT_WORKSPACE.
Rates are calculated from original estimates without rounding. An estimate
with a zero/missing poverty universe is unavailable, not zero prevalence.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from mapclassify import Quantiles, NaturalBreaks

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)
N_CLASSES = 5
COLORS = ["#fff7ec", "#fee8c8", "#fdbb84", "#e34a33", "#7f0000"]
MISSING = "#c7c7c7"

# Load only local supplied inputs and make identifiers safe from numeric coercion.
tracts = gpd.read_file(DATA / "tracts_wa.gpkg")
tracts["GEOID"] = tracts["GEOID"].astype("string")
acs = pd.read_csv(DATA / "acs_wa.csv", dtype={"GEOID": "string"})
king = tracts.loc[(tracts["STATEFP"].astype(str).str.zfill(2) == "53") &
                  (tracts["COUNTYFP"].astype(str).str.zfill(3) == "033")].copy()
assert king.GEOID.is_unique and acs.GEOID.is_unique
acs_fields = ["GEOID", "total_population_est", "median_household_income_usd_est",
              "poverty_universe_est", "below_poverty_est"]
joined = king.merge(acs[acs_fields], on="GEOID", how="left", validate="one_to_one", indicator=True)
assert (joined["_merge"] == "both").all(), "Unmatched King County tract estimates"
joined.drop(columns="_merge", inplace=True)
for c in acs_fields[1:]:
    joined[c] = pd.to_numeric(joined[c], errors="coerce")
den = joined["poverty_universe_est"]
num = joined["below_poverty_est"]
valid = den.gt(0) & num.notna() & np.isfinite(den) & np.isfinite(num) & num.ge(0) & num.le(den)
joined["poverty_rate"] = np.nan
joined.loc[valid, "poverty_rate"] = num[valid] / den[valid]
assert len(joined) == 495 and valid.sum() == 494
assert np.isfinite(joined.loc[valid, "poverty_rate"]).all()
assert joined.loc[valid, "poverty_rate"].between(0, 1).all()

rates = joined.loc[valid, "poverty_rate"].to_numpy(dtype=float)
# Retain classifier's unrounded bin edges. Class membership is mapclassify's
# convention: values <= each upper bound enter that class (left-closed at min).
np.random.seed(2024)
q = Quantiles(rates, k=N_CLASSES)
np.random.seed(2024)
j = NaturalBreaks(rates, k=N_CLASSES, initial=20)
assert len(q.bins) == N_CLASSES and len(j.bins) == N_CLASSES
joined["quantile_class"] = pd.Series(pd.NA, index=joined.index, dtype="Int64")
joined["natural_breaks_class"] = pd.Series(pd.NA, index=joined.index, dtype="Int64")
joined.loc[valid, "quantile_class"] = q.yb + 1
joined.loc[valid, "natural_breaks_class"] = j.yb + 1
assert joined.loc[valid, "quantile_class"].between(1, 5).all()
assert joined.loc[valid, "natural_breaks_class"].between(1, 5).all()

# To allow straightforward review, store both classification intervals with
# their upper limits in metadata columns and exact rate/class values by tract.
def labels(bins):
    lower = float(rates.min())
    result = []
    for upper in bins:
        result.append(f"{lower*100:.2f}%–≤{upper*100:.2f}%")
        lower = float(upper)
    return result
q_labels, j_labels = labels(q.bins), labels(j.bins)
joined["quantile_label"] = joined["quantile_class"].map({i+1: q_labels[i] for i in range(5)}).astype("string")
joined["natural_breaks_label"] = joined["natural_breaks_class"].map({i+1: j_labels[i] for i in range(5)}).astype("string")
joined["rate_status"] = np.where(valid, "available", "unavailable: zero/missing/invalid poverty universe or count")

# CSV has one record per King County tract, retains counts and full precision rate.
cols = ["GEOID", "NAMELSAD", "total_population_est", "median_household_income_usd_est",
        "poverty_universe_est", "below_poverty_est", "poverty_rate", "rate_status",
        "quantile_class", "quantile_label", "natural_breaks_class", "natural_breaks_label"]
joined[cols].sort_values("GEOID").to_csv(OUT / "map_data.csv", index=False, float_format="%.12g")

# Project to Washington State Plane North (meters) for a geographically
# appropriate regional display. The exact same extent, palette, and missing
# treatment are used in both maps.
plotdata = joined.to_crs("EPSG:2285")
minx, miny, maxx, maxy = plotdata.total_bounds
padx, pady = (maxx-minx)*0.035, (maxy-miny)*0.035
extent = (minx-padx, maxx+padx, miny-pady, maxy+pady)

for filename, field, breaks, title, scheme_name in [
    ("map_a.png", "quantile_class", q.bins, "A · Quantiles", "Within-county rank"),
    ("map_b.png", "natural_breaks_class", j.bins, "B · Natural breaks", "Within-county clusters"),
]:
    fig, ax = plt.subplots(figsize=(10.2, 10.5), facecolor="white")
    # Explicitly draw classes 1..5 so colors and labels remain consistent.
    for klass, color in enumerate(COLORS, start=1):
        subset = plotdata.loc[plotdata[field].eq(klass)]
        if len(subset):
            subset.plot(ax=ax, color=color, edgecolor="#ffffff", linewidth=0.22, zorder=2)
    missing = plotdata.loc[plotdata[field].isna()]
    if len(missing):
        missing.plot(ax=ax, color=MISSING, edgecolor="#555555", linewidth=0.35,
                     hatch="////", zorder=3)
    ax.set_xlim(extent[0], extent[1]); ax.set_ylim(extent[2], extent[3]); ax.set_axis_off()
    ax.set_title(f"King County, Washington · Poverty rate by census tract\n{title}",
                 fontsize=18, loc="left", weight="bold", pad=17)
    subtitle = ("Below-poverty estimate ÷ poverty-universe estimate | " + scheme_name +
                " | 494 of 495 tracts classifiable")
    ax.text(0.0, 1.005, subtitle, transform=ax.transAxes, ha="left", va="bottom",
            fontsize=10.5, color="#333333")
    handles = []
    lower = rates.min()
    for i, (upper, color) in enumerate(zip(breaks, COLORS)):
        # More compact but precise legend; bins are (previous bound, upper],
        # except first includes the observed minimum.
        if i == 0:
            label = f"≤ {upper*100:.2f}%"
        else:
            label = f"> {breaks[i-1]*100:.2f}% to ≤ {upper*100:.2f}%"
        handles.append(Patch(facecolor=color, edgecolor="#777777", label=label))
    handles.append(Patch(facecolor=MISSING, edgecolor="#555555", hatch="////",
                         label="Unavailable estimate (1 tract)"))
    ax.legend(handles=handles, title="Tract poverty rate", loc="lower left",
              frameon=True, framealpha=0.97, fontsize=9.2, title_fontsize=10,
              borderpad=0.8, labelspacing=0.65)
    fig.text(0.01, 0.015,
             "Tract-level estimates summarize areas, not individuals. Class breaks alter appearance, not estimates. "
             "ACS vintage and margins of error were not supplied.",
             ha="left", va="bottom", fontsize=8.5, color="#333333")
    fig.subplots_adjust(left=0.035, right=0.98, top=0.91, bottom=0.045)
    fig.savefig(OUT / filename, dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)

# Decision evidence, based only on observed rates and class memberships.
q_top = set(joined.loc[joined["quantile_class"] == 5, "GEOID"])
j_top = set(joined.loc[joined["natural_breaks_class"] == 5, "GEOID"])
q_assign = joined.loc[valid, "quantile_class"].astype(int).to_numpy()
j_assign = joined.loc[valid, "natural_breaks_class"].astype(int).to_numpy()
changed = int((q_assign != j_assign).sum())
lo, hi = float(rates.min()), float(rates.max())
qwords = " ".join(q_labels)
jwords = " ".join(j_labels)
nodata_id = ", ".join(joined.loc[~valid, "GEOID"].tolist()) or "none"
classes_q = ", ".join(str(int(x)) for x in q.counts)
classes_j = ", ".join(str(int(x)) for x in j.counts)
note = f"""# King County tract poverty maps: classification decision

## Measure and coverage
The mapped measure is `below_poverty_est / poverty_universe_est` for each census tract (ACS estimates; no rounding before classification). The supplied files yield **{len(joined)}** King County tracts, of which **{int(valid.sum())}** have valid rates. The observed range is **{lo*100:.2f}%–{hi*100:.2f}%**. Tract **{nodata_id}** has a zero poverty-universe denominator and is unavailable—not a 0% rate. It is hatched gray in both maps. Source vintage and margins of error are absent from the supplied table, so neither currency nor statistical reliability can be assessed; these are area summaries, not individual conditions.

## What changes
Map A uses five county quantiles (roughly equal tract counts; counts by class: {classes_q}). It highlights the highest-ranked fifth as a broad relative-priority cohort. Map B uses five natural-breaks groups (counts: {classes_j}), emphasizing clusters in the skewed distribution and isolating the extreme upper tail. The highest class contains **{len(q_top)}** tracts in A but **{len(j_top)}** in B; **{len(q_top & j_top)}** are in both. Thus the most extreme B tracts are nested within A's broader high-rate group, while A labels {len(q_top)-len(j_top)} additional tracts in its top category. Across all valid tracts, **{changed} of {int(valid.sum())}** change class. Class changes are visual re-labelings, not changes in underlying estimates.

## Recommendation
Use **Map A (quantiles)** as the planning-facing overview when the purpose is to compare relative tract rank and identify a reasonably broad cohort for follow-up. Pair it with `map_data.csv` for actual rates, and use Map B as a sensitivity view that shows the small extreme tail without making it the sole definition of disadvantage. Neither scheme establishes an eligibility threshold or proves that a darker tract differs significantly from a lighter one. Confirm the ACS vintage and review margins of error before operational targeting; combine rates with population counts and community evidence where decisions require need or service volumes.

## Classification details
Five classes; quantiles versus natural breaks, both calculated on the same 494 unrounded valid rates. Each class includes values up to and including its upper break; exact breaks and tract assignments are in `map_data.csv`. Both maps share a sequential palette and visibly distinguish unavailable data.
"""
(OUT / "decision_note.md").write_text(note)
print(f"Wrote outputs to {OUT}; tracts={len(joined)}, valid={int(valid.sum())}, q-top={len(q_top)}, natural-top={len(j_top)}, shared={len(q_top & j_top)}, reassigned={changed}")
'''
(ws/'analysis.py').write_text(script)
print('wrote',ws/'analysis.py', 'bytes',len(script))