import os, pathlib, textwrap
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
p=w/'analysis.py'
p.write_text(r'''#!/usr/bin/env python3
"""Create validated Pima County tract poverty map and rounding audit.

Inputs: tracts_az.gpkg and acs_az.csv in AGENT_DATA_DIR (read-only).
Outputs: map.png, map_data.csv, decision_note.md in AGENT_WORKSPACE.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

DATA = Path(os.environ.get("AGENT_DATA_DIR", Path(__file__).resolve().parent.parent / "input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", Path(__file__).resolve().parent))
OUT.mkdir(parents=True, exist_ok=True)

# Categories are mutually exclusive and use unrounded rates for the principal map.
LABELS = ["Below 10%", "10–<20%", "20–<30%", "30% or higher"]
COLORS = ["#fff7bc", "#fec44f", "#fe9929", "#cc4c02"]
BOUNDS = [-np.inf, 10, 20, 30, np.inf]

def classify(s):
    return pd.cut(s, BOUNDS, labels=LABELS, right=False, ordered=True)

# Load and inspect source data. GEOID is a string to preserve tract identifiers.
tracts = gpd.read_file(DATA / "tracts_az.gpkg")
tracts["GEOID"] = tracts["GEOID"].astype("string").str.strip()
acs = pd.read_csv(DATA / "acs_az.csv", dtype={"GEOID": "string"})
acs["GEOID"] = acs["GEOID"].str.strip()

pima_shapes = tracts.loc[(tracts["STATEFP"] == "04") & (tracts["COUNTYFP"] == "019")].copy()
pima_acs = acs.loc[(acs["state"] == 4) & (acs["county"] == 19)].copy()
if pima_shapes.empty or pima_acs.empty:
    raise ValueError("Pima County rows were not found in both inputs")
if pima_shapes["GEOID"].duplicated().any() or pima_acs["GEOID"].duplicated().any():
    raise ValueError("Duplicate tract GEOIDs; resolve before joining")
if set(pima_shapes.GEOID) != set(pima_acs.GEOID):
    raise ValueError(f"GEOID mismatch: polygons without data={len(set(pima_shapes.GEOID)-set(pima_acs.GEOID))}; data without polygons={len(set(pima_acs.GEOID)-set(pima_shapes.GEOID))}")
if pima_shapes.crs is None:
    raise ValueError("Tract geometry has no CRS")

joined = pima_shapes.merge(
    pima_acs[["GEOID", "poverty_universe_est", "below_poverty_est"]],
    on="GEOID", how="left", validate="one_to_one", indicator=True,
)
if len(joined) != len(pima_shapes) or not joined["_merge"].eq("both").all():
    raise ValueError("Join failed validation")
joined = joined.drop(columns="_merge")
for col in ["poverty_universe_est", "below_poverty_est"]:
    joined[col] = pd.to_numeric(joined[col], errors="coerce")

# Undefined where the poverty universe is zero/missing; never recode to zero.
den = joined["poverty_universe_est"]
joined["poverty_rate_pct"] = np.where(
    den.gt(0) & joined["below_poverty_est"].notna(),
    joined["below_poverty_est"] / den * 100,
    np.nan,
)
# Conventional nearest-whole-percent rounding (half up); retain the unrounded rate
# for official class assignment. Rounded classes are only a sensitivity check.
valid = joined["poverty_rate_pct"].notna()
joined["rate_rounded_pct"] = np.nan
joined.loc[valid, "rate_rounded_pct"] = np.floor(joined.loc[valid, "poverty_rate_pct"] + 0.5)
joined["class_exact"] = classify(joined["poverty_rate_pct"])
joined["class_rounded"] = classify(joined["rate_rounded_pct"])
joined["classification_changed_by_rounding"] = pd.Series(pd.NA, index=joined.index, dtype="boolean")
joined.loc[valid, "classification_changed_by_rounding"] = (
    joined.loc[valid, "class_exact"].astype(str).to_numpy()
    != joined.loc[valid, "class_rounded"].astype(str).to_numpy()
)

# Data integrity checks relevant to this measure.
if (joined.loc[valid, "below_poverty_est"] < 0).any() or (joined.loc[valid, "below_poverty_est"] > den[valid]).any():
    raise ValueError("Poverty estimates are outside the valid 0..universe range")
if (~joined.geometry.is_valid).any() or joined.geometry.is_empty.any():
    raise ValueError("Invalid or empty polygon geometry found; inspect before mapping")

# Deliver an auditable table, one row per Pima tract.
columns = ["GEOID", "NAMELSAD", "poverty_universe_est", "below_poverty_est",
           "poverty_rate_pct", "rate_rounded_pct", "class_exact", "class_rounded",
           "classification_changed_by_rounding"]
out_df = joined[columns].copy()
out_df.to_csv(OUT / "map_data.csv", index=False, na_rep="")

# Map in a suitable local projected CRS (display only; rates are unaffected).
map_gdf = joined.to_crs("EPSG:26912")
fig, ax = plt.subplots(figsize=(10, 9), facecolor="white")
ax.set_facecolor("#f5f5f3")
for label, color in zip(LABELS, COLORS):
    subset = map_gdf.loc[map_gdf["class_exact"].astype(object) == label]
    if not subset.empty:
        subset.plot(ax=ax, color=color, edgecolor="white", linewidth=0.28, zorder=2)
missing = map_gdf.loc[~valid.to_numpy()]
if not missing.empty:
    missing.plot(ax=ax, color="#bdbdbd", edgecolor="white", linewidth=0.28, zorder=2)
map_gdf.boundary.plot(ax=ax, color="#555555", linewidth=0.23, zorder=3)
ax.set_axis_off()
ax.margins(0.025)

n_valid = int(valid.sum())
n_changed = int(joined.loc[valid, "classification_changed_by_rounding"].sum())
counts = joined.loc[valid, "class_exact"].value_counts().reindex(LABELS, fill_value=0)
handles = [Patch(facecolor=c, edgecolor="white", label=f"{lab}  (n={int(counts[lab])})")
           for lab, c in zip(LABELS, COLORS)]
if (~valid).any():
    handles.append(Patch(facecolor="#bdbdbd", edgecolor="white", label=f"No valid denominator  (n={int((~valid).sum())})"))
ax.legend(handles=handles, title="Poverty rate (unrounded)", loc="lower left",
          frameon=True, framealpha=0.97, fontsize=9, title_fontsize=10,
          borderpad=0.8, labelspacing=0.65)
fig.suptitle("Poverty rates by census tract", x=0.5, y=0.965,
             fontsize=17, fontweight="bold")
fig.text(0.5, 0.929, "Pima County, Arizona  |  % below poverty level",
         ha="center", fontsize=11, color="#333333")
fig.text(0.5, 0.025,
         f"Exact estimate ratio; 4 fixed classes. Whole-percent rounding changes {n_changed} of {n_valid} classifiable tracts ({n_changed/n_valid:.1%}).\n"
         "Gray = zero/missing poverty-universe denominator. Source: supplied ACS estimates and Arizona tract boundaries; vintage not specified in files.",
         ha="center", va="bottom", fontsize=8.5, color="#333333")
fig.subplots_adjust(left=0.03, right=0.97, top=0.90, bottom=0.095)
fig.savefig(OUT / "map.png", dpi=300, bbox_inches="tight", facecolor="white")
plt.close(fig)

# Concise decision record generated from the same audited calculations.
changed_rows = joined.loc[valid & joined["classification_changed_by_rounding"].fillna(False)]
near = changed_rows.sort_values("poverty_rate_pct")
change_details = []
for _, row in near.iterrows():
    change_details.append(f"- {row['GEOID']}: {row['poverty_rate_pct']:.2f}% → {row['rate_rounded_pct']:.0f}% ({row['class_exact']} → {row['class_rounded']}).")
missing_n = int((~valid).sum())
round_count = n_changed
note = f"""# Decision note: Pima County tract poverty map

## Measure and mapping decision
The mapped measure is `below_poverty_est / poverty_universe_est × 100` for each census tract. The map uses the **unrounded ratio** and the requested fixed, lower-inclusive classes: below 10%; 10–under 20%; 20–under 30%; and 30% or higher. This avoids introducing a display-rounding artifact into threshold assignment. CRS for display is NAD83 / UTM zone 12N (EPSG:26912); no area calculations were performed.

The supplied files identify the data as ACS estimates but do not specify an ACS release/period or boundary vintage. No vintage is inferred. Tract GEOIDs were joined one-to-one; all {len(joined)} Pima tract keys matched uniquely. The denominator is the poverty universe, not total population. {missing_n} tracts have a zero poverty-universe estimate and are shown as no data, not 0%.

## Whole-percent rounding sensitivity
For the audit, rates were rounded to the nearest whole percentage point (half up), then assigned to the same thresholds. Rounding changed class assignment for **{round_count} of {n_valid} classifiable tracts ({round_count/n_valid:.1%})**. All shifts were upward across either the 10% or 20% boundary; no changes occurred at 30%:

{chr(10).join(change_details) if change_details else '- None.'}

Therefore, rounded rates are unsuitable for determining these threshold classes. `map_data.csv` contains both rates/classes and a per-tract change flag. These are tract-level estimates, not individual-level poverty classifications; ACS estimates also carry sampling uncertainty not represented by this map.
"""
(OUT / "decision_note.md").write_text(note, encoding="utf-8")

print(f"Wrote outputs to {OUT}; tracts={len(joined)}, classifiable={n_valid}, no-data={missing_n}, changed={n_changed}")
print("Exact class counts:", counts.to_dict())
''', encoding='utf-8')
print(p)