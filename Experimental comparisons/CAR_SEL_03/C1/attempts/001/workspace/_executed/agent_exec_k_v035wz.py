import os, textwrap
w=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Create a tract map of estimated residents below poverty in Pima County.

Inputs: tracts_az.gpkg and acs_az.csv in AGENT_DATA_DIR (or ../input).
Outputs: map.png, map_data.csv, decision_note.md in AGENT_WORKSPACE (or this folder).
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

HERE = Path(__file__).resolve().parent
DATA = Path(os.environ.get("AGENT_DATA_DIR", HERE.parent / "input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", HERE))
OUT.mkdir(parents=True, exist_ok=True)

# Input counts are estimates; mapped quantity is an absolute count, not a rate.
acs = pd.read_csv(DATA / "acs_az.csv", dtype={"GEOID": str})
tracts = gpd.read_file(DATA / "tracts_az.gpkg")
acs["GEOID"] = acs["GEOID"].str.zfill(11)
tracts["GEOID"] = tracts["GEOID"].astype(str).str.zfill(11)
pima_acs = acs.loc[(acs["state"] == 4) & (acs["county"] == 19)].copy()
pima_geo = tracts.loc[(tracts["STATEFP"].astype(str).str.zfill(2) == "04") &
                      (tracts["COUNTYFP"].astype(str).str.zfill(3) == "019")].copy()
if pima_acs.empty or pima_geo.empty:
    raise ValueError("No Pima County records found in both inputs")
if pima_acs.GEOID.duplicated().any() or pima_geo.GEOID.duplicated().any():
    raise ValueError("GEOIDs must be unique within each input")
if pima_acs["below_poverty_est"].isna().any():
    raise ValueError("Below-poverty count contains missing values; do not treat as zero")

joined = pima_geo.merge(
    pima_acs[["GEOID", "NAME", "total_population_est", "poverty_universe_est", "below_poverty_est"]],
    on="GEOID", how="outer", validate="one_to_one", indicator=True
)
if not (joined["_merge"] == "both").all():
    raise ValueError("Tract/count geography mismatch: " + str(joined["_merge"].value_counts().to_dict()))
joined = joined.drop(columns="_merge")
joined["below_poverty_est"] = joined["below_poverty_est"].astype("int64")
if (joined.below_poverty_est < 0).any():
    raise ValueError("Negative estimated counts are invalid")

# Deliberately separate observed zero counts; divide positive counts into quartiles.
# For these data, integer category limits are 0; 1-194; 195-382; 383-774; 775+.
positive = joined.loc[joined.below_poverty_est > 0, "below_poverty_est"]
q = np.quantile(positive, [0.25, 0.50, 0.75])
breaks = np.floor(q).astype(int)
# Labels remain exhaustive and non-overlapping even if quantile cutpoints tie.
b1, b2, b3 = map(int, breaks)
limits = [0, b1, b2, b3]
labels = ["0", f"1–{b1}", f"{b1+1}–{b2}", f"{b2+1}–{b3}", f"{b3+1}+"]
# Strictly increasing cutpoints are expected for this dataset.
if not (0 < b1 < b2 < b3):
    raise ValueError(f"Unexpected/non-distinct positive quantile breaks: {breaks}")
joined["count_class"] = pd.cut(
    joined.below_poverty_est, bins=[-0.5, 0, b1, b2, b3, np.inf],
    labels=labels, include_lowest=True, ordered=True
).astype(str)

# Public deliverable table: one row per Pima tract; estimates retain their source names.
fields = ["GEOID", "NAME", "total_population_est", "poverty_universe_est", "below_poverty_est", "count_class"]
joined[fields].sort_values("GEOID").to_csv(OUT / "map_data.csv", index=False)

# Project for a visually suitable local map; no area/density calculation is made.
mapg = joined.to_crs("EPSG:32612")
colors = ["#f1f1f1", "#fff3b0", "#fec44f", "#fe9929", "#cc4c02"]
fig, ax = plt.subplots(figsize=(10, 9), facecolor="white")
ax.set_facecolor("white")
for label, color in zip(labels, colors):
    subset = mapg.loc[mapg.count_class == label]
    if not subset.empty:
        subset.plot(ax=ax, color=color, edgecolor="white", linewidth=0.32, zorder=2)
# Emphasize county perimeter without adding a competing thematic layer.
mapg.dissolve().boundary.plot(ax=ax, color="#38434a", linewidth=1.2, zorder=3)
ax.set_aspect("equal")
ax.margins(0.025)
ax.set_axis_off()
fig.suptitle("Estimated residents below poverty by census tract", x=0.11, y=0.965,
             ha="left", fontsize=17, fontweight="bold", color="#202a30")
fig.text(0.11, 0.925, "Pima County, Arizona  |  estimated counts, not poverty rates",
         ha="left", fontsize=11.5, color="#46545c")
handles = [Patch(facecolor=c, edgecolor="white", label=l) for l, c in zip(labels, colors)]
leg = ax.legend(handles=handles, title="Estimated residents\nbelow poverty",
                loc="lower left", bbox_to_anchor=(0.015, 0.015), frameon=True,
                framealpha=0.97, facecolor="white", edgecolor="#d5dadd",
                fontsize=9.5, title_fontsize=10, labelspacing=0.6)
leg._legend_box.align = "left"
fig.text(0.11, 0.025,
         "Source: supplied tract estimates (acs_az.csv) and Arizona tract boundaries (tracts_az.gpkg).\n"
         "Estimate year/vintage is not identified in supplied files. Counts are tract totals; larger counts may reflect larger populations.",
         ha="left", va="bottom", fontsize=8, color="#536168")
fig.subplots_adjust(left=0.04, right=0.97, top=0.88, bottom=0.10)
fig.savefig(OUT / "map.png", dpi=220, bbox_inches="tight", facecolor="white")
plt.close(fig)

# Record decision and validation in a concise companion note.
note = f"""# Map decision note

- **Question / measure:** Where are the largest estimated numbers of Pima County residents below poverty? Each tract is shaded by `below_poverty_est` (an absolute estimated resident count), not by a poverty rate. The county has {len(joined):,} tracts; mapped counts sum to {joined.below_poverty_est.sum():,}.
- **Geography and join:** Selected Arizona state FIPS 04 / Pima County FIPS 019. Joined count records to tract polygons by 11-character Census GEOID, validated one-to-one with complete coverage. All {len(joined):,} geography records matched.
- **Classification:** Five ordered categories, with zero shown separately, then quartiles among positive tract counts: **0; 1–{b1}; {b1+1}–{b2}; {b2+1}–{b3}; {b3+1}+**. Quantile breaks support relative comparison across tracts; exact ranges are shown in the legend. Breaks are specific to these data.
- **Interpretation / caveat:** This is a map of estimated totals, not risk or prevalence. Higher totals may reflect tract population as well as poverty; do not interpret them as higher rates. Polygons show tract-level totals, not where individual residents live. Zero is retained as a distinct observed estimate; missing values are not recoded to zero.
- **Provenance limitation:** The supplied CSV and GeoPackage identify estimates and tract boundaries but do not specify an estimate year/vintage or further source/method metadata. This limitation is stated on the map; no date or external source is inferred.
"""
(OUT / "decision_note.md").write_text(note, encoding="utf-8")

# Assertions verify totals, row uniqueness, output table and rendered artifact.
assert len(joined) == 270 and joined.GEOID.is_unique
assert int(joined.below_poverty_est.sum()) == int(pima_acs.below_poverty_est.sum())
assert (joined.count_class.notna()).all()
assert (OUT / "map.png").stat().st_size > 10_000
assert len(pd.read_csv(OUT / "map_data.csv")) == len(joined)
print(f"Created outputs in {OUT}; tracts={len(joined)}, count total={joined.below_poverty_est.sum():,}, breaks={breaks.tolist()}")
'''
open(w+'/analysis.py','w').write(script)
