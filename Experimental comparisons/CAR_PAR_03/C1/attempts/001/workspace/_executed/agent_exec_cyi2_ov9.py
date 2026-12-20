import os,textwrap
w=os.environ['AGENT_WORKSPACE']
script=r'''from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
from matplotlib.cm import ScalarMappable

DATA = Path(os.environ.get("AGENT_DATA_DIR", "../input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", "."))
POLYGONS = DATA / "tracts_az.gpkg"
TABLE = DATA / "acs_az.csv"
REFERENCE = 20.0  # percent
COUNTY_FIPS = "021"  # Pinal County, Arizona

# Read codes as strings so leading zeroes are retained.
tracts = gpd.read_file(POLYGONS)
acs = pd.read_csv(TABLE, dtype={"GEOID": "string", "county": "string"})
if tracts.crs is None:
    raise ValueError("Tract polygons have no CRS.")
for frame in (tracts, acs):
    frame["GEOID"] = frame["GEOID"].astype("string").str.strip()
tracts = tracts.loc[(tracts["STATEFP"] == "04") & (tracts["COUNTYFP"] == COUNTY_FIPS)].copy()
acs = acs.loc[(acs["state"] == "04") & (acs["county"] == COUNTY_FIPS)].copy()
if tracts["GEOID"].isna().any() or acs["GEOID"].isna().any():
    raise ValueError("Null tract identifier found.")
if tracts["GEOID"].duplicated().any() or acs["GEOID"].duplicated().any():
    raise ValueError("Expected unique tract GEOIDs in both inputs.")
if set(tracts.GEOID) != set(acs.GEOID):
    raise ValueError(f"Tract ID mismatch; polygon-only={len(set(tracts.GEOID)-set(acs.GEOID))}, table-only={len(set(acs.GEOID)-set(tracts.GEOID))}")

for col in ("poverty_universe_est", "below_poverty_est"):
    acs[col] = pd.to_numeric(acs[col], errors="coerce")
# A rate is undefined for zero/missing poverty universe; preserve as missing.
valid = acs["poverty_universe_est"].gt(0) & acs["below_poverty_est"].notna()
acs["poverty_rate_pct"] = np.nan
acs.loc[valid, "poverty_rate_pct"] = 100 * acs.loc[valid, "below_poverty_est"] / acs.loc[valid, "poverty_universe_est"]
acs["difference_from_20pp"] = acs["poverty_rate_pct"] - REFERENCE
acs["comparison"] = np.select(
    [acs["difference_from_20pp"].isna(), acs["difference_from_20pp"].lt(0), acs["difference_from_20pp"].gt(0)],
    ["No data (undefined rate)", "Below 20%", "Above 20%"], default="At 20%"
)

keep = ["GEOID", "poverty_universe_est", "below_poverty_est", "poverty_rate_pct", "difference_from_20pp", "comparison"]
joined = tracts.merge(acs[keep], on="GEOID", how="left", validate="one_to_one")
# Deliver tidy, tract-level data with source estimates and calculated measures.
csv_cols = ["GEOID", "NAME", "poverty_universe_est", "below_poverty_est", "poverty_rate_pct", "difference_from_20pp", "comparison"]
joined[csv_cols].sort_values("GEOID").to_csv(OUT / "map_data.csv", index=False, float_format="%.3f")

# EPSG:26912 is a suitable local projected CRS for Pinal County; use it for rendering.
plot_gdf = joined.to_crs("EPSG:26912")
fig = plt.figure(figsize=(11, 8.2), facecolor="white")
ax = fig.add_axes([0.06, 0.11, 0.78, 0.72])
# Symmetric scale around zero makes colors directly comparable on either side of target.
valid_d = plot_gdf["difference_from_20pp"].dropna()
limit = max(25.0, float(np.ceil(valid_d.abs().max() / 5) * 5)) if len(valid_d) else 25.0
norm = TwoSlopeNorm(vmin=-limit, vcenter=0, vmax=limit)
cmap = plt.get_cmap("RdBu_r")  # blue below reference; red above
plot_gdf.loc[plot_gdf.difference_from_20pp.isna()].plot(ax=ax, color="#d9d9d9", edgecolor="white", linewidth=0.35)
plot_gdf.loc[plot_gdf.difference_from_20pp.notna()].plot(
    ax=ax, column="difference_from_20pp", cmap=cmap, norm=norm,
    edgecolor="white", linewidth=0.38
)
# Strong county perimeter for orientation.
plot_gdf.dissolve().boundary.plot(ax=ax, color="#263238", linewidth=1.15)
ax.set_axis_off()
ax.set_aspect("equal")
fig.text(0.06, 0.94, "Pinal County tract poverty rates", fontsize=19, fontweight="bold", ha="left")
fig.text(0.06, 0.895, "Difference from a 20% reference value  |  percentage points", fontsize=11.5, ha="left", color="#36454f")
sm = ScalarMappable(norm=norm, cmap=cmap); sm.set_array([])
cax = fig.add_axes([0.87, 0.23, 0.027, 0.48])
cb = fig.colorbar(sm, cax=cax, extend="both")
cb.set_label("Poverty rate − 20%\n(percentage points)", fontsize=10, labelpad=11)
cb.set_ticks(np.linspace(-limit, limit, 5))
cb.ax.tick_params(labelsize=9)
fig.text(0.87, 0.16, "Blue: below 20%\nRed: above 20%\nGray: no valid rate", fontsize=9, va="top", linespacing=1.5)
N = len(joined); nvalid = int(joined.difference_from_20pp.notna().sum())
fig.text(0.06, 0.055,
         f"{N} census tracts; {nvalid} with valid estimates. ACS estimates in supplied table (vintage not specified).\n"
         "Rate = below-poverty estimate ÷ poverty-universe estimate × 100. Gray indicates an undefined rate, not zero.",
         fontsize=8.5, ha="left", color="#424242")
fig.savefig(OUT / "map.png", dpi=300, bbox_inches="tight", facecolor="white")
plt.close(fig)
print(f"Wrote map.png and map_data.csv: {N} tracts, {nvalid} valid rates; reference={REFERENCE:.0f}%")
print(f"Valid tract rates below/at/above 20%: {(valid_d<0).sum()}/{(valid_d==0).sum()}/{(valid_d>0).sum()}; range={valid_d.min():.2f} to {valid_d.max():.2f} pp")
'''
open(os.path.join(w,'analysis.py'),'w').write(script)
