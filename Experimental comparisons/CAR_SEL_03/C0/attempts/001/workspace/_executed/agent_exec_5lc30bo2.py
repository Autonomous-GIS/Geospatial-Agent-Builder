import os, textwrap
w=os.environ['AGENT_WORKSPACE']
script = r'''#!/usr/bin/env python3
"""Build a tract-level choropleth of estimated residents below poverty in Pima County.

Inputs (read-only): AGENT_DATA_DIR/acs_az.csv and tracts_az.gpkg
Outputs: map.png, map_data.csv, decision_note.md in AGENT_WORKSPACE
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

# Preserve FIPS identifiers as strings, including leading zeroes.
acs = pd.read_csv(DATA / "acs_az.csv", dtype={"state": str, "county": str, "GEOID": str})
tracts = gpd.read_file(DATA / "tracts_az.gpkg")
acs["GEOID"] = acs["GEOID"].str.zfill(11)
tracts["GEOID"] = tracts["GEOID"].astype(str).str.zfill(11)

# Arizona=04, Pima County=019. Join on full 11-digit tract GEOID.
acs_pima = acs.loc[(acs["state"].str.zfill(2) == "04") & (acs["county"].str.zfill(3) == "019")].copy()
geo_pima = tracts.loc[(tracts["STATEFP"] == "04") & (tracts["COUNTYFP"] == "019")].copy()
assert len(acs_pima) == 270 and len(geo_pima) == 270, (len(acs_pima), len(geo_pima))
assert acs_pima["GEOID"].is_unique and geo_pima["GEOID"].is_unique
joined = geo_pima.merge(acs_pima, on="GEOID", how="left", validate="one_to_one", suffixes=("_geo", "_acs"))
assert joined["below_poverty_est"].notna().all(), "Missing poverty estimates after GEOID join"
assert (joined["below_poverty_est"] >= 0).all()
assert np.allclose(joined["below_poverty_est"], np.round(joined["below_poverty_est"]))
assert joined.crs is not None

# Public-facing data table: estimates and denominator context, but no rate is mapped or computed.
mapdata = joined[["GEOID", "NAME_acs", "below_poverty_est", "poverty_universe_est", "total_population_est"]].copy()
mapdata = mapdata.rename(columns={
    "GEOID": "tract_geoid",
    "NAME_acs": "tract_name",
    "below_poverty_est": "residents_below_poverty_est",
    "poverty_universe_est": "poverty_universe_est",
    "total_population_est": "total_population_est",
})
mapdata["residents_below_poverty_est"] = mapdata["residents_below_poverty_est"].astype("int64")
mapdata = mapdata.sort_values("tract_geoid")
mapdata.to_csv(OUT / "map_data.csv", index=False)

# Use five quantile classes, reflecting this right-skewed count distribution.
# Breaks are computed from Pima observations; right-closed intervals make exact boundaries reproducible.
values = joined["below_poverty_est"].astype(float).to_numpy()
breaks = np.quantile(values, [0.2, 0.4, 0.6, 0.8])
class_ids = np.digitize(values, breaks, right=True)  # categories 0..4
palette = ["#fff7bc", "#fee391", "#fec44f", "#fe9929", "#cc4c02"]
joined["_class"] = class_ids

# Use a local metric projection for a proportionally correct county map and scale bar.
plot_gdf = joined.to_crs("EPSG:26912")
state = tracts.to_crs("EPSG:26912")
county_lines = state.dissolve(by="COUNTYFP")
pima_outline = plot_gdf.dissolve()

fig = plt.figure(figsize=(13.5, 8.4), facecolor="#fbfaf7")
fig.text(0.055, 0.945, "PEOPLE BELOW POVERTY", fontsize=10, fontweight="bold", color="#8c3f0a", family="DejaVu Sans")
fig.text(0.055, 0.895, "Pima County, Arizona", fontsize=25, fontweight="bold", color="#202b36", family="DejaVu Sans")
fig.text(0.055, 0.855, "Estimated number of residents below poverty in each census tract  ·  ACS estimates", fontsize=11.5, color="#47515b")

ax = fig.add_axes([0.045, 0.18, 0.73, 0.61])
ax.set_facecolor("#fbfaf7")
# tract polygons: low-to-high warm sequential palette; thin white boundaries aid dense urban tracts.
for i, color in enumerate(palette):
    plot_gdf.loc[plot_gdf["_class"] == i].plot(ax=ax, color=color, edgecolor="#fffdf8", linewidth=0.30, zorder=2)
pima_outline.boundary.plot(ax=ax, color="#3b4247", linewidth=1.05, zorder=3)
minx, miny, maxx, maxy = plot_gdf.total_bounds
padx, pady = (maxx-minx)*0.025, (maxy-miny)*0.06
ax.set_xlim(minx-padx, maxx+padx)
ax.set_ylim(miny-pady, maxy+pady)
ax.set_aspect("equal")
ax.set_axis_off()

# Scale bar (20 km), placed within the map frame.
bar_x = minx + 0.035*(maxx-minx)
bar_y = miny + 0.075*(maxy-miny)
bar_len = 20_000
ax.plot([bar_x, bar_x+bar_len], [bar_y, bar_y], color="#252b30", lw=3, solid_capstyle="butt", zorder=5)
ax.plot([bar_x, bar_x], [bar_y-950, bar_y+950], color="#252b30", lw=1, zorder=5)
ax.plot([bar_x+bar_len, bar_x+bar_len], [bar_y-950, bar_y+950], color="#252b30", lw=1, zorder=5)
ax.text(bar_x+bar_len/2, bar_y+2_200, "20 km", ha="center", va="bottom", fontsize=8.5, color="#252b30",
        bbox=dict(boxstyle="round,pad=0.2", facecolor="#fbfaf7", edgecolor="none", alpha=0.9), zorder=6)
# North arrow
nx, ny = maxx-0.035*(maxx-minx), maxy-0.13*(maxy-miny)
ax.annotate("N", (nx, ny+8_000), ha="center", va="bottom", fontsize=9, fontweight="bold", color="#30383e", zorder=6)
ax.annotate("", (nx, ny+6_500), (nx, ny), arrowprops=dict(arrowstyle="-|>", color="#30383e", lw=1.3), zorder=6)

# Arizona locator inset, based solely on supplied statewide tract geometries.
loc = fig.add_axes([0.805, 0.635, 0.16, 0.20])
state_outline = state.dissolve(by="COUNTYFP")
state_outline.plot(ax=loc, color="#e8e6e0", edgecolor="#a7a7a2", linewidth=0.35)
pima_locator = state.loc[state["COUNTYFP"] == "019"].dissolve()
pima_locator.plot(ax=loc, color="#d95f0e", edgecolor="#7d3108", linewidth=0.65)
loc.set_title("ARIZONA", fontsize=8, fontweight="bold", color="#59616a", pad=3)
loc.set_axis_off()

# Count classes described as inclusive integer ranges (source estimates are whole-person counts).
limits = [0.0, *breaks.tolist(), float(values.max())]
labels = []
for i in range(5):
    lower = int(np.floor(limits[i])) if i == 0 else int(np.floor(limits[i]) + 1)
    upper = int(np.floor(limits[i+1])) if i < 4 else int(np.ceil(limits[i+1]))
    labels.append(f"{lower:,}–{upper:,}")
# For right-closed quantile bins, 0 begins the first bin; integer-labeled edges match actual allocation.
legend_handles = [Patch(facecolor=palette[i], edgecolor="#d7d1c5", linewidth=0.4, label=labels[i]) for i in range(5)]
fig.legend(handles=legend_handles, title="ESTIMATED RESIDENTS\nBELOW POVERTY", loc="upper left",
           bbox_to_anchor=(0.805, 0.595), frameon=False, fontsize=10, title_fontsize=9.5,
           labelspacing=0.85, handlelength=1.35, handleheight=1.05, borderaxespad=0)
fig.text(0.805, 0.375, "Five quantile classes\n(about 54 tracts each)", fontsize=9, color="#59616a", linespacing=1.5)
fig.text(0.805, 0.285, "270 census tracts", fontsize=10, fontweight="bold", color="#30383e")
fig.text(0.805, 0.245, "Darker = larger\nestimated count", fontsize=9, color="#59616a", linespacing=1.5)

fig.text(0.055, 0.105, "Counts, not poverty rates. Each tract is shaded by its estimated number of people below poverty.", fontsize=10.2, color="#30383e")
fig.text(0.055, 0.071, "Source: supplied Arizona ACS tract estimates and Census tract boundaries. ACS vintage is not identified in the supplied files.", fontsize=8.5, color="#646b70")
fig.text(0.055, 0.045, "Estimates are not exact counts; tract totals reflect population size as well as poverty prevalence. No uncertainty intervals were supplied.", fontsize=8.5, color="#646b70")
fig.savefig(OUT / "map.png", dpi=220, facecolor=fig.get_facecolor(), bbox_inches="tight", pad_inches=0.18)
plt.close(fig)
print(f"Wrote {OUT / 'map.png'}, {OUT / 'map_data.csv'} ({len(mapdata)} tracts; below-poverty estimate sum={int(values.sum()):,}).")
'''
open(os.path.join(w,'analysis.py'),'w').write(script)
print('script bytes',len(script))