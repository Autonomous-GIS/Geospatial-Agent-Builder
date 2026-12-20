import os,textwrap
w=os.environ['AGENT_WORKSPACE']
code=r'''#!/usr/bin/env python3
"""Map Pima County tract poverty rates and quantify whole-percent rounding effects.

Inputs: tracts_az.gpkg and acs_az.csv in AGENT_DATA_DIR.
Outputs: map.png, map_data.csv, decision_note.md in AGENT_WORKSPACE.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

DATA = Path(os.environ.get("AGENT_DATA_DIR", "../input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", "."))
OUT.mkdir(parents=True, exist_ok=True)

# Poverty rate uses the ACS poverty universe, not total population.
shapes = gpd.read_file(DATA / "tracts_az.gpkg", layer="tracts")
acs = pd.read_csv(DATA / "acs_az.csv", dtype={"tract": str})
acs["tract"] = acs["tract"].str.replace(r"\.0$", "", regex=True).str.zfill(6)
acs["geoid"] = (acs["state"].astype(int).astype(str).str.zfill(2)
                + acs["county"].astype(int).astype(str).str.zfill(3)
                + acs["tract"])
# Census county FIPS 019 = Pima County, Arizona (state FIPS 04).
pima = shapes.loc[(shapes["STATEFP"] == "04") & (shapes["COUNTYFP"] == "019")].copy()
poverty = acs.loc[(acs["state"] == 4) & (acs["county"] == 19)].copy()
if pima.empty or poverty.empty:
    raise ValueError("No Pima County tracts found in the provided inputs")
if poverty["geoid"].duplicated().any():
    raise ValueError("Duplicate ACS tract GEOIDs")
data = pima.merge(poverty, left_on="GEOID", right_on="geoid", how="left", validate="one_to_one")
if data["poverty_universe_est"].isna().any():
    raise ValueError("Some Pima tract geometries have no matching ACS records")

valid = data["poverty_universe_est"].gt(0) & data["below_poverty_est"].notna()
data["poverty_rate_pct"] = np.where(valid, 100 * data["below_poverty_est"] / data["poverty_universe_est"], np.nan)
# Conventional nearest-integer rounding (half up), rather than Python's ties-to-even.
data["poverty_rate_rounded_pct"] = np.where(valid, np.floor(data["poverty_rate_pct"] + 0.5), np.nan)
labels = ["Below 10%", "10–<20%", "20–<30%", "30% or higher"]
def classify(x):
    return np.select([x < 10, (x >= 10) & (x < 20), (x >= 20) & (x < 30), x >= 30], labels, default="No data")
data["class_exact"] = classify(data["poverty_rate_pct"])
data["class_after_rounding"] = classify(data["poverty_rate_rounded_pct"])
data["classification_changed"] = np.where(valid, data["class_exact"] != data["class_after_rounding"], pd.NA)

# Export tract attributes and both classifications, retaining ACS estimates for auditability.
cols = ["GEOID", "NAME_x", "poverty_universe_est", "below_poverty_est", "poverty_rate_pct",
        "poverty_rate_rounded_pct", "class_exact", "class_after_rounding", "classification_changed"]
out = data[cols].rename(columns={"GEOID":"GEOID", "NAME_x":"tract_name"})
out.to_csv(OUT / "map_data.csv", index=False, float_format="%.6f")

valid_data = data.loc[valid].copy()
changed = valid_data["class_exact"] != valid_data["class_after_rounding"]
counts = valid_data["class_exact"].value_counts().reindex(labels, fill_value=0)
rounded_counts = valid_data["class_after_rounding"].value_counts().reindex(labels, fill_value=0)
# Project locally for an accurate layout and scale bar.
plot = data.to_crs("EPSG:26912")
fig, ax = plt.subplots(figsize=(10.3, 9.1), facecolor="#fbfaf7")
ax.set_facecolor("#fbfaf7")
colors = ["#fff1d6", "#f6bd83", "#e77b5b", "#9f2856"]
color_by_label = dict(zip(labels, colors))
for label in labels:
    plot.loc[plot["class_exact"] == label].plot(ax=ax, color=color_by_label[label], edgecolor="#fffdf8", linewidth=0.42)
plot.loc[~valid].plot(ax=ax, color="#d7d9dc", edgecolor="#fffdf8", linewidth=0.42, hatch="///")
# Strong county perimeter, built from the tract boundaries.
plot.dissolve().boundary.plot(ax=ax, color="#30343b", linewidth=1.15)
handles = [Patch(facecolor=color_by_label[l], edgecolor="white", label=l) for l in labels]
if (~valid).any(): handles.append(Patch(facecolor="#d7d9dc", edgecolor="white", hatch="///", label="No valid denominator"))
leg = ax.legend(handles=handles, title="Poverty rate", loc="lower left", frameon=True,
                framealpha=0.97, facecolor="white", edgecolor="#d6d6d6", fontsize=10, title_fontsize=11)
leg.get_frame().set_linewidth(0.7)
ax.set_title("Pima County, Arizona | Poverty by census tract", loc="left", fontsize=16, weight="bold", color="#20252b", pad=20)
ax.text(0, 1.012, "Share of the poverty universe below poverty level • ACS estimates", transform=ax.transAxes,
        ha="left", va="bottom", fontsize=10.4, color="#4c535a")
ax.text(0.99, 0.015,
        f"{len(valid_data)} tracts mapped  |  {int(changed.sum())} change class if rounded to whole % ({changed.mean():.1%})",
        transform=ax.transAxes, ha="right", va="bottom", fontsize=9.1, color="#343a40",
        bbox=dict(boxstyle="round,pad=0.45", facecolor="white", edgecolor="#d6d6d6", alpha=.96))
# North arrow and scale bar, in projected metres.
xmin, ymin, xmax, ymax = plot.total_bounds
ax.set_xlim(xmin - (xmax-xmin)*.025, xmax + (xmax-xmin)*.025)
ax.set_ylim(ymin - (ymax-ymin)*.025, ymax + (ymax-ymin)*.025)
ax.annotate("N", xy=(.955,.96), xytext=(.955,.895), xycoords="axes fraction", textcoords="axes fraction",
            ha="center", va="center", fontsize=10, weight="bold", color="#30343b",
            arrowprops=dict(arrowstyle="-|>", color="#30343b", lw=1.35))
bar_len = 20000
bx = xmin + (xmax-xmin)*.055; by = ymin + (ymax-ymin)*.055
ax.plot([bx,bx+bar_len],[by,by], color="#30343b", lw=2.4, solid_capstyle="butt")
ax.plot([bx,bx],[by-900,by+900], color="#30343b", lw=1.1)
ax.plot([bx+bar_len,bx+bar_len],[by-900,by+900], color="#30343b", lw=1.1)
ax.text(bx+bar_len/2, by+2300, "20 km", ha="center", va="bottom", fontsize=8.5, color="#30343b")
ax.set_axis_off()
fig.subplots_adjust(left=.035, right=.97, top=.90, bottom=.045)
fig.savefig(OUT / "map.png", dpi=220, facecolor=fig.get_facecolor(), bbox_inches="tight")
plt.close(fig)

# Write a concise, evidence-based decision note with the observed sensitivity.
changed_by_exact = valid_data.loc[changed, "class_exact"].value_counts()
changed_by_round = valid_data.loc[changed, "class_after_rounding"].value_counts()
# Boundary-near cases are within 0.5 percentage points of any cutoff.
distance = np.min(np.abs(valid_data["poverty_rate_pct"].to_numpy()[:,None] - np.array([10,20,30])[None,:]), axis=1)
near = int((distance < 0.5).sum())
missing = len(data) - len(valid_data)
class_lines = "\n".join(f"- {label}: {int(counts[label])} tracts" for label in labels)
rounded_lines = "\n".join(f"- {label}: {int(rounded_counts[label])} tracts" for label in labels)
note = f"""# Decision note: poverty-rate classification\n\n## Method and map choice\nThe map assigns tracts using the unrounded rate: below-poverty estimate divided by the ACS poverty-universe estimate, multiplied by 100. It uses Pima County tract geometries (Arizona county FIPS 019), joined by 11-digit tract GEOID. The mapped classes are below 10%, 10–under 20%, 20–under 30%, and 30% or higher. Keeping the rate unrounded for class assignment avoids boundary changes caused only by display precision.\n\n## Rounding assessment\nWhole-percent rates were computed by conventional nearest-integer rounding (half up), then classified with the same thresholds. Of {len(valid_data)} tracts with a valid denominator, **{int(changed.sum())} ({changed.mean():.1%}) change class**. {near} tract rates are within 0.5 percentage points of a class boundary; those close cases account for class sensitivity to rounding. Exact-rate class counts:\n{class_lines}\n\nCounts after rounding first:\n{rounded_lines}\n\n## Data caveat\n{missing} of {len(data)} county tracts have no positive poverty-universe denominator and are shown as no data (hatched), rather than assigned a poverty rate. Values are estimates, not exact population counts. `map_data.csv` reports both rates/classes and a tract-level change flag so the sensitivity can be checked directly.\n"""
(OUT / "decision_note.md").write_text(note, encoding="utf-8")
print(f"tracts={len(data)}, valid={len(valid_data)}, missing={missing}, changed={int(changed.sum())} ({changed.mean():.1%})")
print("exact counts:", counts.to_dict())
print("rounded counts:", rounded_counts.to_dict())
print("near-boundary (<0.5pp):", near)
print("outputs:", *(str(OUT / f) for f in ["map.png", "map_data.csv", "decision_note.md"]))
'''
open(os.path.join(w,'analysis.py'),'w').write(code)
print('written',len(code))