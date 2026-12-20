import os,textwrap
ws=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Build Washington county road-inventory comparison maps and county metrics.

Reads counties.geojson, roads_wa.gpkg, and county_population.csv from
AGENT_DATA_DIR; writes the four requested deliverables into AGENT_WORKSPACE.
"""
import os
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch

DATA = Path(os.environ.get("AGENT_DATA_DIR", "../input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", "."))
OUT.mkdir(parents=True, exist_ok=True)
LENGTH_CRS = "EPSG:32610"  # appropriate regional metric CRS for Washington
MAP_CRS = "EPSG:5070"     # equal-area display projection

counties = gpd.read_file(DATA / "counties.geojson")
counties = counties.loc[counties["STATEFP"].astype(str).str.zfill(2).eq("53"),
                        ["GEOID", "NAME", "CENSUSAREA", "geometry"]].copy()
counties["GEOID"] = counties["GEOID"].astype(str).str.zfill(5)
pop = pd.read_csv(DATA / "county_population.csv")
pop["GEOID"] = pop["GEOID"].astype(str).str.zfill(5)

roads = gpd.read_file(DATA / "roads_wa.gpkg")
if roads.crs is None:
    raise ValueError("Road layer has no coordinate reference system")
roads["county_geoid"] = roads["county_geoid"].astype(str).str.zfill(5)
roads["length_mi"] = roads.to_crs(LENGTH_CRS).geometry.length / 1609.344
road_totals = roads.groupby("county_geoid", dropna=False)["length_mi"].sum()
counties["road_miles"] = counties["GEOID"].map(road_totals)
counties = counties.merge(pop[["GEOID", "population_2024"]], on="GEOID", how="left", validate="one_to_one")
if counties[["road_miles", "population_2024"]].isna().any().any():
    missing = counties.loc[counties[["road_miles", "population_2024"]].isna().any(axis=1), "NAME"].tolist()
    raise ValueError(f"Missing road/population data for counties: {missing}")
if (counties["population_2024"] <= 0).any():
    raise ValueError("Population denominator must be positive")

counties["population_2024"] = counties["population_2024"].astype(int)
counties["road_km"] = counties["road_miles"] * 1.609344
counties["road_miles_per_1000_residents"] = counties["road_miles"] * 1000 / counties["population_2024"]
counties["land_area_sq_mi"] = counties["CENSUSAREA"].astype(float)
counties["road_miles_per_sq_mi"] = counties["road_miles"] / counties["land_area_sq_mi"]
counties["raw_length_rank_low_to_high"] = counties["road_miles"].rank(method="min").astype(int)
counties["per_capita_rank_low_to_high"] = counties["road_miles_per_1000_residents"].rank(method="min").astype(int)
# Five equal-count county groups. For plotting, 1 is lowest and 5 is highest.
counties["raw_length_quintile"] = pd.qcut(counties["road_miles"].rank(method="first"), 5, labels=False).astype(int) + 1
counties["per_capita_quintile"] = pd.qcut(counties["road_miles_per_1000_residents"].rank(method="first"), 5, labels=False).astype(int) + 1
counties["raw_bottom_quintile"] = counties["raw_length_quintile"].eq(1)
counties["per_capita_bottom_quintile"] = counties["per_capita_quintile"].eq(1)

# Machine-readable county table, one row per Washington county.
cols = ["GEOID", "NAME", "population_2024", "land_area_sq_mi", "road_miles", "road_km",
        "road_miles_per_1000_residents", "road_miles_per_sq_mi", "raw_length_rank_low_to_high",
        "per_capita_rank_low_to_high", "raw_length_quintile", "per_capita_quintile",
        "raw_bottom_quintile", "per_capita_bottom_quintile"]
counties[cols].sort_values("GEOID").to_csv(OUT / "map_data.csv", index=False, float_format="%.3f")

palette = ["#f7fbff", "#c6dbef", "#6baed6", "#2171b5", "#08306b"]
labels = ["Lowest 20%", "20–40%", "40–60%", "60–80%", "Highest 20%"]

def render(field, filename, title, subtitle, legend_title):
    g = counties.to_crs(MAP_CRS).copy()
    vals = g[field].astype(int)
    cmap = ListedColormap(palette)
    norm = BoundaryNorm(np.arange(0.5, 5.6, 1), cmap.N)
    fig, ax = plt.subplots(figsize=(11.5, 8.2), facecolor="white")
    g.plot(column=field, ax=ax, cmap=cmap, norm=norm, edgecolor="#ffffff",
           linewidth=0.75, antialiased=True)
    ax.set_axis_off()
    ax.set_title(title, loc="left", fontsize=19, fontweight="bold", pad=18, color="#172b3a")
    ax.text(0, 1.005, subtitle, transform=ax.transAxes, ha="left", va="bottom",
            fontsize=10.5, color="#435665")
    # Explicit discrete legend avoids implying a continuous scale; class breaks are county quantiles.
    handles = [Patch(facecolor=palette[i], edgecolor="#9aaab5", label=labels[i]) for i in range(5)]
    leg = ax.legend(handles=handles, title=legend_title, loc="lower left", frameon=True,
                    framealpha=0.97, fontsize=9, title_fontsize=9, borderpad=0.8,
                    labelspacing=0.55)
    leg.get_frame().set_edgecolor("#d0d8dd")
    fig.text(0.12, 0.035,
             "County boundaries: Census county polygons. Roads: supplied mapped-road inventory; lengths summed by county. "
             "Equal-count classes (8 counties each); lower values are not proof of inadequate service.",
             ha="left", va="bottom", fontsize=8.3, color="#52616b", wrap=True)
    fig.subplots_adjust(left=0.08, right=0.97, top=0.86, bottom=0.11)
    fig.savefig(OUT / filename, dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)

render("raw_length_quintile", "original_map.png",
       "Total mapped road length by Washington county",
       "Inventory total (miles) — larger counties and larger populations tend to accumulate more road miles",
       "Total road miles")
render("per_capita_quintile", "revised_map.png",
       "Mapped road length relative to county population",
       "Miles of mapped road per 1,000 residents (2024 population) — a demand-scaled inventory proxy",
       "Miles per 1,000 residents")
print(f"Wrote deliverables to {OUT}; {len(counties)} counties, {len(roads):,} road features")
'''
open(ws+'/analysis.py','w').write(script)
