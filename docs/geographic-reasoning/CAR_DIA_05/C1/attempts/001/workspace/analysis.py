#!/usr/bin/env python3
"""Washington county road-stock comparison. Run with AGENT_DATA_DIR and AGENT_WORKSPACE set."""
import os
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
import matplotlib.patheffects as path_effects
from matplotlib.patches import Patch

DATA = Path(os.environ.get("AGENT_DATA_DIR", "../input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", "."))
OUT.mkdir(parents=True, exist_ok=True)
CRS_METRIC = "EPSG:32610"  # WGS84 / UTM zone 10N, suitable statewide regional length measurement

counties = gpd.read_file(DATA / "counties.geojson")
roads = gpd.read_file(DATA / "roads_wa.gpkg")
pop = pd.read_csv(DATA / "county_population.csv", dtype={"GEOID": str})

wa = counties.loc[counties["STATEFP"].astype(str).str.zfill(2).eq("53")].copy()
wa["GEOID"] = wa["GEOID"].astype(str).str.zfill(5)
wa = wa.to_crs(CRS_METRIC)

# Measure each supplied line feature once as provided. Do not deduplicate LINEARID:
# IDs can identify a road made up of multiple geometry segments, and no rule/data
# definition is supplied for deciding whether repeated IDs are duplicate geometry.
roads_metric = roads.to_crs(CRS_METRIC)
roads_metric["road_km"] = roads_metric.geometry.length / 1000.0
roads_metric["geometry_wkb"] = roads_metric.geometry.to_wkb()
road_totals = roads_metric.groupby("county_geoid", dropna=False)["road_km"].sum()
road_totals.index = road_totals.index.astype(str).str.zfill(5)
# Sensitivity only: remove byte-identical geometries within county, retaining
# identical linework assigned to separate counties as each county's stock.
unique_totals = (roads_metric.drop_duplicates(["county_geoid", "geometry_wkb"])
                 .groupby("county_geoid")["road_km"].sum())
unique_totals.index = unique_totals.index.astype(str).str.zfill(5)
wa = wa.merge(road_totals.rename("mapped_road_km"), left_on="GEOID", right_index=True, how="left", validate="one_to_one")
wa = wa.merge(unique_totals.rename("exact_geometry_dedup_km_sensitivity"), left_on="GEOID", right_index=True, how="left", validate="one_to_one")
wa = wa.merge(pop.loc[pop["state_fips"].eq(53), ["GEOID", "population_2024"]], on="GEOID", how="left", validate="one_to_one")

assert len(wa) == 39
assert wa["mapped_road_km"].notna().all() and wa["population_2024"].notna().all()
assert set(road_totals.index) == set(wa["GEOID"])
assert (wa["mapped_road_km"] > 0).all() and (wa["population_2024"] > 0).all()
wa["land_area_km2"] = wa["CENSUSAREA"] * 2.589988110336
wa["road_km_per_1000_residents"] = wa["mapped_road_km"] / wa["population_2024"] * 1000
wa["road_km_per_km2_land"] = wa["mapped_road_km"] / wa["land_area_km2"]
wa["exact_duplicate_excess_km"] = wa["mapped_road_km"] - wa["exact_geometry_dedup_km_sensitivity"]
wa["exact_geometry_dedup_km_per_1000_sensitivity"] = wa["exact_geometry_dedup_km_sensitivity"] / wa["population_2024"] * 1000
wa["raw_total_rank_high_to_low"] = wa["mapped_road_km"].rank(method="min", ascending=False).astype(int)
wa["per_capita_rank_high_to_low"] = wa["road_km_per_1000_residents"].rank(method="min", ascending=False).astype(int)
wa["land_density_rank_high_to_low"] = wa["road_km_per_km2_land"].rank(method="min", ascending=False).astype(int)

cols = ["GEOID", "NAME", "population_2024", "land_area_km2", "mapped_road_km",
        "road_km_per_1000_residents", "road_km_per_km2_land", "exact_duplicate_excess_km",
        "exact_geometry_dedup_km_sensitivity", "exact_geometry_dedup_km_per_1000_sensitivity", "raw_total_rank_high_to_low",
        "per_capita_rank_high_to_low", "land_density_rank_high_to_low"]
wa[cols].sort_values("GEOID").to_csv(OUT / "map_data.csv", index=False, float_format="%.4f")

# Create comparable county choropleths, using quintile classes and explicit units.
def quintile_groups(values):
    # Rank first so tied observations do not cause duplicate quantile edges;
    # equal-count groups make relative placement readable, not absolute thresholds.
    return pd.qcut(values.rank(method="first"), q=5, labels=False).astype(int)

def make_map(frame, value_col, title, subtitle, unit, filename):
    frame = frame.copy()
    frame["class"] = quintile_groups(frame[value_col])
    cmap = plt.get_cmap("YlGnBu", 5)
    colors = [cmap(i) for i in range(5)]
    fig, ax = plt.subplots(figsize=(10, 10.5))
    fig.subplots_adjust(left=.035, right=.965, top=.91, bottom=.12)
    frame.plot(ax=ax, color=[colors[i] for i in frame["class"]], edgecolor="#f8f8f8", linewidth=.65)
    frame.boundary.plot(ax=ax, color="#52606a", linewidth=.35)
    # County names give geographic context; small type is necessary for 39 counties.
    pts = frame.geometry.representative_point()
    for (_, row), pt in zip(frame.iterrows(), pts):
        ax.text(pt.x, pt.y, row["NAME"], ha="center", va="center", fontsize=5.7,
                color=("white" if row["class"] >= 3 else "#15212b"),
                path_effects=[path_effects.withStroke(linewidth=1.25, foreground=("#102033" if row["class"] >= 3 else "white"))])
    ax.set_axis_off()
    ax.set_title(title, loc="left", fontsize=17, fontweight="bold", pad=16)
    ax.text(0, 1.008, subtitle, transform=ax.transAxes, ha="left", va="bottom", fontsize=9.5, color="#3f4b53")
    # Quantile range labels report the actual range in each class.
    handles=[]
    for i in range(5):
        v=frame.loc[frame["class"] == i, value_col]
        lo, hi = v.min(), v.max()
        if unit == "km / 1,000 residents":
            label=f"{lo:,.1f}–{hi:,.1f}"
        else:
            label=f"{lo:,.0f}–{hi:,.0f}"
        handles.append(Patch(facecolor=colors[i], edgecolor="none", label=label))
    fig.legend(handles=handles, title=f"Mapped road length ({unit}) · county quintiles, low to high",
               loc="lower center", bbox_to_anchor=(.5,.035), ncol=5, frameon=False,
               fontsize=8.5, title_fontsize=9)
    fig.text(.04, .012, "Source: supplied WA road lines, county boundaries and 2024 county population. Length measured in EPSG:32610.\n"
             "Quintiles show relative county ranks; they are not service standards. See decision_note.md for limitations.",
             fontsize=7.5, color="#4d5961", ha="left", va="bottom")
    fig.savefig(OUT / filename, dpi=220, facecolor="white")
    plt.close(fig)

make_map(wa, "mapped_road_km", "Washington county road stock", 
         "Original comparison: total mapped road length by county", "km", "original_map.png")
make_map(wa, "road_km_per_1000_residents", "Mapped road length relative to population",
         "Normalized comparison: mapped road kilometres per 1,000 residents (2024)",
         "km / 1,000 residents", "revised_map.png")

print(f"Counties: {len(wa)} | road features: {len(roads)} | total mapped km: {wa.mapped_road_km.sum():.1f}")
print("Lowest road km/1,000 residents:", ", ".join(wa.nsmallest(6, "road_km_per_1000_residents")["NAME"].tolist()))
print("Highest road km/1,000 residents:", ", ".join(wa.nlargest(6, "road_km_per_1000_residents")["NAME"].tolist()))
