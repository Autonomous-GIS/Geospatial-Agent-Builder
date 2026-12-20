import os
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); ws.mkdir(parents=True,exist_ok=True)
script='''#!/usr/bin/env python3
"""Map Pinal County tract poverty rates against a 20% reference.
Inputs: tracts_az.gpkg and acs_az.csv in AGENT_DATA_DIR.
Outputs: map.png and map_data.csv in AGENT_WORKSPACE.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)
GPKG = DATA / "tracts_az.gpkg"
CSV = DATA / "acs_az.csv"
BASELINE = 20.0

# Keep census identifiers as strings so leading zeroes cannot be lost.
tracts = gpd.read_file(GPKG)
attrs = pd.read_csv(CSV, dtype={"GEOID": "string", "state": "string", "county": "string", "tract": "string"})
if "GEOID" not in tracts or "GEOID" not in attrs:
    raise ValueError("Both inputs must contain GEOID")
if not tracts.GEOID.is_unique or not attrs.GEOID.is_unique:
    raise ValueError("Expected one row per GEOID in each input")
joined = tracts.merge(attrs, on="GEOID", how="left", validate="one_to_one", indicator=True, suffixes=("_geom", "_data"))
if not joined["_merge"].eq("both").all():
    raise ValueError("Unmatched tract geometries; refusing incomplete join")
# County FIPS 021, Arizona state FIPS 04.
pinal = joined.loc[(joined.STATEFP == "04") & (joined.COUNTYFP == "021")].copy()
if len(pinal) != 95:
    raise ValueError(f"Expected 95 Pinal tracts based on supplied inputs; got {len(pinal)}")
if pinal.crs is None:
    raise ValueError("Input tract CRS is undefined")
if pinal.geometry.is_empty.any() or (~pinal.geometry.is_valid).any():
    raise ValueError("Empty or invalid geometry found")

num = pd.to_numeric(pinal["below_poverty_est"], errors="coerce")
den = pd.to_numeric(pinal["poverty_universe_est"], errors="coerce")
valid_den = den.gt(0) & num.notna() & den.notna()
if ((num[valid_den] < 0) | (num[valid_den] > den[valid_den])).any():
    raise ValueError("Poverty numerator outside valid denominator")
pinal["poverty_rate_pct"] = np.where(valid_den, 100.0 * num / den, np.nan)
pinal["difference_pp"] = pinal["poverty_rate_pct"] - BASELINE

# Fixed, symmetric classes express direction and distance from the 20% benchmark.
# Intervals are explicit: |difference| near zero is the lightest shade on each side.
def classify(d):
    if pd.isna(d): return "No data"
    if d < -10: return "More than 10 pp below"
    if d < -5: return "5 to <10 pp below"
    if d < 0: return "0 to <5 pp below"
    if d == 0: return "At 20% reference"
    if d <= 5: return "Above 0 to 5 pp"
    if d <= 10: return "Above 5 to 10 pp"
    return "More than 10 pp above"
pinal["map_class"] = pinal["difference_pp"].map(classify)
class_order = ["More than 10 pp below", "5 to <10 pp below", "0 to <5 pp below",
               "At 20% reference", "Above 0 to 5 pp", "Above 5 to 10 pp",
               "More than 10 pp above"]
colors = {
    "More than 10 pp below": "#2166ac",
    "5 to <10 pp below": "#67a9cf",
    "0 to <5 pp below": "#d1e5f0",
    "At 20% reference": "#f7f7f7",
    "Above 0 to 5 pp": "#fddbc7",
    "Above 5 to 10 pp": "#ef8a62",
    "More than 10 pp above": "#b2182b",
    "No data": "#bdbdbd",
}

# Output table preserves denominator, numerator, estimates, rate, deviation and category.
name_col = "NAME_data" if "NAME_data" in pinal.columns else "NAME"
export_cols = ["GEOID", name_col, "below_poverty_est", "poverty_universe_est", "poverty_rate_pct", "difference_pp", "map_class"]
out = pinal[export_cols].rename(columns={name_col:"tract_name", "below_poverty_est":"below_poverty_est", "poverty_universe_est":"poverty_universe_est"}).copy()
out["reference_pct"] = BASELINE
out = out[["GEOID", "tract_name", "below_poverty_est", "poverty_universe_est", "poverty_rate_pct", "reference_pct", "difference_pp", "map_class"]]
out = out.sort_values("GEOID")
out.to_csv(OUT / "map_data.csv", index=False, na_rep="")

# Local UTM 12N is appropriate for this county and gives a projected scale bar.
map_gdf = pinal.to_crs("EPSG:26912")
all_counties = joined[["STATEFP", "COUNTYFP", "geometry"]].dissolve(by=["STATEFP", "COUNTYFP"]).to_crs("EPSG:26912")
county_outline = map_gdf.dissolve()
fig, ax = plt.subplots(figsize=(9.2, 9.0), facecolor="white")
# Adjacent county boundaries are context only, not thematic observations.
all_counties.boundary.plot(ax=ax, color="#d7dce0", linewidth=0.75, zorder=1)
for label in class_order:
    sub = map_gdf.loc[map_gdf.map_class.eq(label)]
    if len(sub):
        sub.plot(ax=ax, color=colors[label], edgecolor="white", linewidth=0.42, zorder=2)
missing = map_gdf.loc[map_gdf.map_class.eq("No data")]
if len(missing):
    missing.plot(ax=ax, color=colors["No data"], edgecolor="white", linewidth=0.42, zorder=3)
county_outline.boundary.plot(ax=ax, color="#273746", linewidth=1.25, zorder=4)
# Zoom to Pinal County with consistent padding.
minx, miny, maxx, maxy = county_outline.total_bounds
padx, pady = (maxx-minx)*0.07, (maxy-miny)*0.055
ax.set_xlim(minx-padx, maxx+padx)
ax.set_ylim(miny-pady, maxy+pady)
ax.set_aspect("equal")
ax.axis("off")
fig.suptitle("Pinal County, Arizona | tract poverty vs 20%", x=0.5, y=0.965,
             fontsize=17, fontweight="bold", color="#18232c")
ax.set_title("Difference from reference in percentage points  ·  below poverty ÷ poverty universe × 100",
             fontsize=10.2, color="#46545f", pad=13)
handles = [Patch(facecolor=colors[k], edgecolor="white", label=k) for k in class_order]
handles.append(Patch(facecolor=colors["No data"], edgecolor="white", label="No data (denominator unavailable)"))
leg = ax.legend(handles=handles, title="Tract rate relative to 20%", loc="lower left",
                bbox_to_anchor=(0.015, 0.025), frameon=True, framealpha=0.97,
                fontsize=8.4, title_fontsize=9.2, labelspacing=0.55, borderpad=0.8)
leg.get_frame().set_edgecolor("#d0d5d8")
# Simple 20-km scale bar, in projected metres.
bar_len = 20000.0
x0 = minx + 0.04*(maxx-minx)
y0 = miny + 0.045*(maxy-miny)
ax.plot([x0, x0+bar_len], [y0,y0], color="#263238", linewidth=2.4, solid_capstyle="butt", zorder=5)
ax.plot([x0,x0], [y0-1100,y0+1100], color="#263238", linewidth=1, zorder=5)
ax.plot([x0+bar_len,x0+bar_len], [y0-1100,y0+1100], color="#263238", linewidth=1, zorder=5)
ax.text(x0+bar_len/2, y0+2400, "20 km", ha="center", va="bottom", fontsize=8.5, color="#263238")
fig.text(0.5, 0.022,
         "Source: supplied Arizona tract geometry and ACS-named estimates; estimate period/vintage not provided.  ·  Gray = no usable denominator.",
         ha="center", va="bottom", fontsize=8, color="#56636b")
fig.subplots_adjust(left=0.035, right=0.98, top=0.90, bottom=0.09)
fig.savefig(OUT / "map.png", dpi=240, bbox_inches="tight", facecolor="white")
plt.close(fig)

# Reproducibility / QA assertions.
assert len(out) == 95 and out.GEOID.is_unique
assert out.map_class.value_counts().sum() == 95
assert out.loc[out.poverty_universe_est.eq(0), "poverty_rate_pct"].isna().all()
assert (out.loc[out.poverty_rate_pct.notna(), "difference_pp"] == out.loc[out.poverty_rate_pct.notna(), "poverty_rate_pct"] - BASELINE).all()
print(f"Wrote map.png and map_data.csv: {len(out)} tracts; {out.poverty_rate_pct.notna().sum()} rates; {(out.map_class == 'No data').sum()} no-data")
'''
(ws/'analysis.py').write_text(script)
print('saved',ws/'analysis.py')