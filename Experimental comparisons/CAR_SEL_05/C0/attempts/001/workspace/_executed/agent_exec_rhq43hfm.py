import os
w=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Build a county comparison map of mapped Arizona road miles per resident.

Inputs are read-only files in AGENT_DATA_DIR; outputs are written to
AGENT_WORKSPACE. Mapped road length includes Census MTFCC S1100, S1200,
and S1400 (primary, secondary, local roads). Length is measured in UTM 12N.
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

roads = gpd.read_file(DATA / "roads_az.gpkg")
counties = gpd.read_file(DATA / "counties.geojson")
pop = pd.read_csv(DATA / "county_population.csv")

# Limit to conventional mapped roads; intentionally exclude vehicular trails,
# ramps, service/private roads, paths, driveways, and other non-road classes.
road_codes = {"S1100", "S1200", "S1400"}
roads = roads.loc[roads["MTFCC"].isin(road_codes)].copy()
roads = roads.to_crs("EPSG:26912")
roads["mapped_miles"] = roads.geometry.length / 1609.344
road_totals = roads.groupby("county_geoid", as_index=False)["mapped_miles"].sum()

az = counties.loc[counties["STATEFP"].astype(str).str.zfill(2).eq("04")].copy()
az["GEOID"] = az["GEOID"].astype(str).str.zfill(5)
road_totals["county_geoid"] = road_totals["county_geoid"].astype(str).str.zfill(5)
pop["GEOID"] = pop["GEOID"].astype(str).str.zfill(5)
# Left join makes any missing road/population match visible as an error rather
# than silently dropping a county.
az = az.merge(road_totals, left_on="GEOID", right_on="county_geoid", how="left")
az = az.merge(pop[["GEOID", "population_2024"]], on="GEOID", how="left")
if len(az) != 15 or az["mapped_miles"].isna().any() or az["population_2024"].isna().any():
    raise ValueError("Expected complete road/population values for all 15 Arizona counties")
az["road_miles_per_1000_residents"] = az["mapped_miles"] / az["population_2024"] * 1000
if (az["population_2024"] <= 0).any():
    raise ValueError("Population denominator must be positive")

# Portable, explicit CSV: all county observations plus denominator and numerator.
table = az[["GEOID", "NAME", "mapped_miles", "population_2024", "road_miles_per_1000_residents"]].copy()
table = table.rename(columns={"NAME": "county", "mapped_miles": "mapped_road_miles"})
table = table.sort_values("county")
table["mapped_road_miles"] = table["mapped_road_miles"].round(2)
table["road_miles_per_1000_residents"] = table["road_miles_per_1000_residents"].round(2)
table.to_csv(OUT / "map_data.csv", index=False)

# Five quantile classes give the full county distribution a readable palette;
# exact values are printed in the adjacent ranked table.
vals = az["road_miles_per_1000_residents"].to_numpy()
bounds = np.quantile(vals, np.linspace(0, 1, 6))
# Quantile boundaries are unique for this dataset; guard against ties anyway.
bounds = np.unique(bounds)
if len(bounds) < 3:
    raise ValueError("Insufficient variation for a useful choropleth")
classes = np.digitize(vals, bounds[1:-1], right=True)
colors = ["#fff7bc", "#fee391", "#fec44f", "#fe9929", "#d95f0e"]
colors = colors[:len(bounds)-1]
az["_class"] = classes

# Cartographic panel (left) and a ranked exact-value table (right).
fig = plt.figure(figsize=(13.4, 9.2), facecolor="white")
ax = fig.add_axes([0.035, 0.09, 0.56, 0.79])
for ci, color in enumerate(colors):
    part = az.loc[az["_class"] == ci]
    if not part.empty:
        part.plot(ax=ax, color=color, edgecolor="#65717c", linewidth=0.75, zorder=2)
az.boundary.plot(ax=ax, color="#45515b", linewidth=0.7, zorder=3)
# Label county names on the geography; rates are in the clear ranked panel.
points = az.to_crs("EPSG:26912").copy()
for _, row in points.iterrows():
    pt = row.geometry.representative_point()
    nm = row["NAME"].replace("Santa Cruz", "S. Cruz")
    ax.text(pt.x, pt.y, nm, ha="center", va="center", fontsize=7.1,
            color="#202a33", zorder=4,
            bbox=dict(boxstyle="round,pad=0.12", facecolor="white", alpha=0.68, edgecolor="none"))
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("Arizona mapped road provision", loc="left", fontsize=17, weight="bold", pad=13, color="#152b3c")

# Add quantile legend, with class edge values rather than vague labels.
handles = []
for i, color in enumerate(colors):
    lo, hi = bounds[i], bounds[i+1]
    label = f"{lo:.1f}–{hi:.1f}" if i < len(colors)-1 else f"{lo:.1f}–{hi:.1f}"
    handles.append(Patch(facecolor=color, edgecolor="#65717c", label=label))
leg = ax.legend(handles=handles, title="Road miles / 1,000 residents\n(quantile classes)",
                loc="lower left", bbox_to_anchor=(0.02, 0.01), frameon=True,
                fontsize=8, title_fontsize=8, ncol=1, borderpad=0.7, labelspacing=0.45)
leg.get_frame().set_edgecolor("#ccd4da")

# Right panel: exact mapped rates for every county, ordered high to low.
ax2 = fig.add_axes([0.635, 0.15, 0.34, 0.70]); ax2.axis("off")
ordered = az.sort_values("road_miles_per_1000_residents", ascending=False)
ax2.text(0, 1.02, "County values", fontsize=13, weight="bold", color="#152b3c", transform=ax2.transAxes)
ax2.text(0, 0.975, "Mapped road miles per 1,000 residents", fontsize=8.8, color="#53616b", transform=ax2.transAxes)
ax2.text(0.02, 0.925, "RANK  COUNTY", fontsize=8, weight="bold", color="#53616b", transform=ax2.transAxes)
ax2.text(0.98, 0.925, "RATE", fontsize=8, weight="bold", color="#53616b", ha="right", transform=ax2.transAxes)
row_h = 0.052
for rank, (_, row) in enumerate(ordered.iterrows(), start=1):
    y = 0.89 - (rank-1)*row_h
    color = colors[int(row["_class"])]
    ax2.add_patch(plt.Rectangle((0.02, y-0.012), 0.035, 0.025, transform=ax2.transAxes,
                                facecolor=color, edgecolor="#65717c", linewidth=0.4, clip_on=False))
    ax2.text(0.075, y, f"{rank:>2}  {row['NAME']}", fontsize=8.5, va="center", color="#26343d", transform=ax2.transAxes)
    ax2.text(0.98, y, f"{row['road_miles_per_1000_residents']:.2f}", fontsize=8.5, va="center",
             ha="right", color="#26343d", transform=ax2.transAxes)
    if rank % 2 == 0:
        ax2.plot([0.02, 0.98], [y-0.024, y-0.024], color="#e8ecef", lw=0.45, transform=ax2.transAxes)

fig.text(0.64, 0.105, "Mapped length includes MTFCC S1100, S1200 and S1400 roads.", fontsize=8, color="#53616b")
fig.text(0.64, 0.083, "Population denominator: supplied 2024 county estimates. Length measured in UTM 12N.", fontsize=8, color="#53616b")
fig.text(0.64, 0.061, "Source: supplied roads_az.gpkg, counties.geojson and county_population.csv.", fontsize=8, color="#53616b")
fig.savefig(OUT / "map.png", dpi=220, bbox_inches="tight", facecolor="white")
plt.close(fig)
print(f"Wrote map.png and map_data.csv for {len(table)} counties; rate range {vals.min():.2f}–{vals.max():.2f} mi/1,000.")
'''
open(w+'/analysis.py','w').write(script)
print('saved',len(script))