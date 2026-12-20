import os, textwrap
ws=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Map Pinal County tract poverty estimates against a 20% reference.
Inputs: tracts_az.gpkg (tracts layer), acs_az.csv. Outputs map.png/map_data.csv.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
from matplotlib.cm import ScalarMappable
from matplotlib.patches import Patch

DATA = Path(os.environ.get("AGENT_DATA_DIR", "../input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", "."))
OUT.mkdir(parents=True, exist_ok=True)
REFERENCE = 20.0

# Preserve Census identifiers as strings to prevent loss of leading zeroes.
acs = pd.read_csv(DATA / "acs_az.csv", dtype={"GEOID": str, "state": str, "county": str})
tracts = gpd.read_file(DATA / "tracts_az.gpkg", layer="tracts")
pinal = acs.loc[(acs["state"] == "04") & (acs["county"] == "021")].copy()
if pinal.empty:
    raise ValueError("No Pinal County ACS records (FIPS 04021) found")
pinal["poverty_rate_pct"] = np.where(
    pinal["poverty_universe_est"] > 0,
    100 * pinal["below_poverty_est"] / pinal["poverty_universe_est"], np.nan)
pinal["difference_from_20_pct_points"] = pinal["poverty_rate_pct"] - REFERENCE
pinal["comparison"] = np.select(
    [pinal["poverty_rate_pct"] < REFERENCE, pinal["poverty_rate_pct"] > REFERENCE],
    ["Below 20%", "Above 20%"], default="Equal to 20%")
pinal.loc[pinal["poverty_rate_pct"].isna(), "comparison"] = "No estimate"

# Join on full 11-digit tract GEOID; retain all ACS county rows and check matches.
geo = tracts.loc[tracts["GEOID"].str.startswith("04021")].copy()
merged = geo.merge(pinal, on="GEOID", how="outer", indicator=True, suffixes=("_geometry", ""))
if (merged["_merge"] != "both").any():
    raise ValueError(f"Geometry/ACS GEOID mismatch: {merged['_merge'].value_counts().to_dict()}")
merged.drop(columns="_merge", inplace=True)

cols = ["GEOID", "NAME", "poverty_universe_est", "below_poverty_est",
        "poverty_rate_pct", "difference_from_20_pct_points", "comparison"]
merged[cols].sort_values("GEOID").to_csv(OUT / "map_data.csv", index=False, na_rep="")

# Project for a local, low-distortion county map; statewide county outlines provide context.
plot_crs = "EPSG:26912"
all_counties = tracts[["STATEFP", "COUNTYFP", "geometry"]].dissolve(by=["STATEFP", "COUNTYFP"]).to_crs(plot_crs)
county = merged.to_crs(plot_crs)
fig, ax = plt.subplots(figsize=(10.5, 9), facecolor="white")
fig.subplots_adjust(left=0.06, right=0.83, bottom=0.10, top=0.88)
all_counties.boundary.plot(ax=ax, color="#d8dce1", linewidth=0.55, zorder=1)

valid = county["poverty_rate_pct"].notna()
lo = min(0.0, float(county.loc[valid, "poverty_rate_pct"].min()))
hi = max(40.0, float(county.loc[valid, "poverty_rate_pct"].max()))
# Symmetric diverging range makes the reference point visually central.
span = max(REFERENCE - lo, hi - REFERENCE)
norm = TwoSlopeNorm(vmin=REFERENCE-span, vcenter=REFERENCE, vmax=REFERENCE+span)
cmap = plt.get_cmap("RdYlBu_r")
county.loc[valid].plot(column="poverty_rate_pct", ax=ax, cmap=cmap, norm=norm,
                       edgecolor="white", linewidth=0.52, zorder=3)
if (~valid).any():
    county.loc[~valid].plot(ax=ax, color="#b8bec5", edgecolor="white", linewidth=0.52, zorder=3)
# Strong outline emphasizes the county boundary.
county.boundary.plot(ax=ax, color="#364152", linewidth=1.15, zorder=4)

minx, miny, maxx, maxy = county.total_bounds
padx, pady = (maxx-minx)*0.12, (maxy-miny)*0.09
ax.set_xlim(minx-padx, maxx+padx); ax.set_ylim(miny-pady, maxy+pady)
ax.set_aspect("equal"); ax.axis("off")
sm = ScalarMappable(norm=norm, cmap=cmap); sm.set_array([])
cbar = fig.colorbar(sm, ax=ax, fraction=0.045, pad=0.035, shrink=0.80, extend="both")
cbar.set_label("Population below poverty level (%)", fontsize=10, labelpad=11)
cbar.ax.axhline(REFERENCE, color="#222222", linewidth=2.1)
cbar.ax.text(1.65, REFERENCE, "20% reference", transform=cbar.ax.get_yaxis_transform(),
             va="center", ha="left", fontsize=9, fontweight="bold", color="#222222")
if (~valid).any():
    ax.legend(handles=[Patch(facecolor="#b8bec5", edgecolor="white", label="No estimate")],
              loc="lower left", frameon=True, framealpha=.95, fontsize=9)

n = len(county); above = int((county.poverty_rate_pct > REFERENCE).sum()); below = int((county.poverty_rate_pct < REFERENCE).sum())
weighted = 100*county["below_poverty_est"].sum()/county["poverty_universe_est"].sum()
fig.suptitle("Pinal County, Arizona | Tract poverty rates vs. 20%", x=.5, y=.955,
             fontsize=16, fontweight="bold", color="#172b4d")
fig.text(.5, .918, f"{n} census tracts · {below} below · {above} above · county-wide weighted estimate {weighted:.1f}%",
         ha="center", fontsize=10.5, color="#435166")
fig.text(.06, .035,
         "Tract rates = below-poverty estimate ÷ poverty-universe estimate.\n"
         "Color shows percentage-point level against the 20% midpoint; gray = unavailable. Estimates are not margins of error.",
         ha="left", va="bottom", fontsize=8, color="#596579")
fig.savefig(OUT / "map.png", dpi=220, bbox_inches="tight", facecolor="white")
plt.close(fig)
print(f"Wrote map.png and map_data.csv ({n} tracts; {below} below, {above} above 20%).")
'''
open(os.path.join(ws,'analysis.py'),'w').write(script)
print(os.path.join(ws,'analysis.py'))