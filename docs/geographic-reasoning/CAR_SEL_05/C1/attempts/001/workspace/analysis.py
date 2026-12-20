#!/usr/bin/env python3
"""Map county-level mapped road density for Arizona.

Inputs (read-only): roads_az.gpkg, counties.geojson, county_population.csv
Outputs (AGENT_WORKSPACE): map.png, map_data.csv, decision_note.md
"""
from pathlib import Path
import os
import geopandas as gpd
import pandas as pd
import matplotlib.pyplot as plt
import shapely
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)
CRS = "EPSG:5070"  # CONUS Albers equal-area; suitable for AZ county area and line length.
MILES_PER_METER = 1 / 1609.344

# Keep the source road layer's complete mapped inventory; do not treat missing as zero.
counties = gpd.read_file(DATA / "counties.geojson")
counties = counties.loc[counties["STATEFP"].astype(str).str.zfill(2).eq("04")].copy()
counties["GEOID"] = counties["GEOID"].astype(str).str.zfill(5)
counties["county_name"] = counties["NAME"].astype(str).str.replace(" County", "", regex=False)
roads = gpd.read_file(DATA / "roads_az.gpkg", engine="pyogrio")
if roads.crs is None or counties.crs is None:
    raise ValueError("Input geometry CRS is missing")
if roads.geometry.isna().any() or roads.geometry.is_empty.any():
    raise ValueError("Road geometry has null/empty features; resolve rather than treating as zero")
if roads["county_geoid"].isna().any():
    raise ValueError("Road county attribution is missing")

# County attribution is supplied in the road layer; preserve segment lengths by that key.
road_proj = roads.to_crs(CRS)
road_proj["mapped_road_miles"] = road_proj.geometry.length * MILES_PER_METER
road_agg = road_proj.groupby("county_geoid", as_index=False).agg(
    mapped_road_miles=("mapped_road_miles", "sum"),
    mapped_feature_count=("county_geoid", "size"),
)
county_proj = counties.to_crs(CRS)
# Check supplied county attribution against the polygon containing each segment midpoint.
# Retain county_geoid for aggregation, but disclose modest boundary-key mismatch.
county_geometry = dict(zip(county_proj["GEOID"], county_proj.geometry))
midpoints = shapely.line_interpolate_point(road_proj.geometry.array, 0.5, normalized=True)
assigned_geometry = [county_geometry[key] for key in road_proj["county_geoid"]]
midpoint_in_assigned = shapely.covers(assigned_geometry, midpoints)
outside_count = int((~midpoint_in_assigned).sum())
outside_miles = float(road_proj.loc[~midpoint_in_assigned, "mapped_road_miles"].sum())
county_proj["county_area_sqmi"] = county_proj.geometry.area * MILES_PER_METER**2

pop = pd.read_csv(DATA / "county_population.csv", dtype={"GEOID": str})
pop = pop.loc[pop["state_fips"].eq(4)].copy()
pop["GEOID"] = pop["GEOID"].str.zfill(5)
pop = pop[["GEOID", "population_2024"]]

# Fail closed on missing/extra county keys or incomplete population coverage.
county_ids = set(counties["GEOID"])
if len(counties) != 15 or set(road_agg["county_geoid"]) != county_ids:
    raise ValueError("Arizona county polygon and road county keys do not match exactly")
if pop["GEOID"].duplicated().any() or set(pop["GEOID"]) != county_ids:
    raise ValueError("Arizona population county keys are not complete and unique")

out = county_proj.merge(road_agg, left_on="GEOID", right_on="county_geoid", validate="one_to_one")
out = out.merge(pop, on="GEOID", validate="one_to_one")
out["road_miles_per_sq_mile"] = out["mapped_road_miles"] / out["county_area_sqmi"]
out["road_miles_per_1000_residents"] = out["mapped_road_miles"] / out["population_2024"] * 1000
out = out.sort_values("GEOID").reset_index(drop=True)
if out[["county_area_sqmi", "mapped_road_miles", "population_2024"]].isna().any().any():
    raise ValueError("Null value in required county metrics")

# Audit table includes main mapped metric and the alternative resident denominator.
fields = ["GEOID", "county_name", "county_area_sqmi", "CENSUSAREA",
          "population_2024", "mapped_road_miles", "mapped_feature_count",
          "road_miles_per_sq_mile", "road_miles_per_1000_residents"]
out[fields].rename(columns={"CENSUSAREA": "census_area_sqmi"}).to_csv(
    OUT / "map_data.csv", index=False, float_format="%.4f")

# Choropleth answers an area-normalized planning question; direct county labels show values.
fig, ax = plt.subplots(figsize=(10.2, 10.4), facecolor="white")
ax.set_facecolor("white")
vmin = float(out["road_miles_per_sq_mile"].min())
vmax = float(out["road_miles_per_sq_mile"].max())
cmap = plt.get_cmap("YlGnBu")
out.plot(column="road_miles_per_sq_mile", ax=ax, cmap=cmap,
         norm=Normalize(vmin=vmin, vmax=vmax), edgecolor="#ffffff",
         linewidth=1.4, zorder=1)
# Label county and mapped miles per square mile, not just the fill categories.
for row in out.itertuples():
    pt = row.geometry.representative_point()
    text = f"{row.county_name}\n{row.road_miles_per_sq_mile:.2f}"
    ax.annotate(text, (pt.x, pt.y), ha="center", va="center", zorder=3,
                fontsize=8.2, color="#102b3b", linespacing=1.15,
                bbox=dict(boxstyle="round,pad=0.20", facecolor="white",
                          edgecolor="none", alpha=0.82))

sm = ScalarMappable(norm=Normalize(vmin=vmin, vmax=vmax), cmap=cmap)
sm.set_array([])
cbar = fig.colorbar(sm, ax=ax, fraction=0.045, pad=0.025, shrink=0.75)
cbar.set_label("Mapped road miles per county sq mi", fontsize=9, labelpad=9)
cbar.ax.tick_params(labelsize=8)
fig.suptitle("Arizona counties | mapped road density", x=0.125, y=0.972, ha="left",
             fontsize=16, fontweight="bold", color="#142c3a")
fig.text(0.125, 0.925,
         "Area-normalized line mileage; county labels round to 0.01 mi/sq mi. 2024 population is not the denominator.",
         ha="left", fontsize=9.5, color="#354c59")
ax.text(0.01, 0.01,
        "Source: supplied Arizona road lines and county polygons. All mapped line classes included; see decision note.",
        transform=ax.transAxes, fontsize=7.5, color="#465b66", va="bottom")
ax.set_axis_off()
ax.set_aspect("equal")
fig.subplots_adjust(left=0.04, right=0.91, top=0.86, bottom=0.055)
fig.savefig(OUT / "map.png", dpi=240, bbox_inches="tight", facecolor="white")
plt.close(fig)

# Decision note kept concise and tied to the actual calculated metrics.
minrow = out.loc[out["road_miles_per_sq_mile"].idxmin()]
maxrow = out.loc[out["road_miles_per_sq_mile"].idxmax()]
maricopa = out.loc[out["GEOID"].eq("04013")].iloc[0]
apache = out.loc[out["GEOID"].eq("04001")].iloc[0]
note = f"""# Decision note — Arizona mapped road provision

## Representation and measure
Use a county choropleth of **mapped road miles per county square mile**, rather than total road miles. The ratio reduces the direct advantage that large counties get from having more land. Line lengths and polygon areas were measured after reprojection to EPSG:5070 (CONUS Albers equal-area); county area is the projected polygon area. The map labels each county rounded to 0.01 mi/sq mi; `map_data.csv` preserves the county-level quantities, including mapped line miles, area, feature count, and a population-normalized comparison. Census-reported area is included as an area cross-check.

All {len(roads):,} line features in the supplied roads layer are counted using its `county_geoid` assignment; no road classes were silently dropped. Thus the inventory includes local and major roads, vehicular trails, private/internal and parking-lot roads, and a small number of mapped pedestrian/bike features. It is a mapped-network indicator, not a count of public paved roads.

## What the map reveals
Density ranges from **{minrow.road_miles_per_sq_mile:.2f}** mapped mi/sq mi in {minrow.county_name} to **{maxrow.road_miles_per_sq_mile:.2f}** in {maxrow.county_name}. The map compares mapped line intensity against county land area; it does not let sheer county size stand in for provision. A different planning question yields a different view: the secondary road-mile-per-1,000-residents column ranges from **{maricopa.road_miles_per_1000_residents:.2f}** in Maricopa to **{apache.road_miles_per_1000_residents:.2f}** in Apache. Residents are not interchangeable with land area, so the alternative is not a correction to the map; it highlights the denominator choice.

## Limits
County averages conceal within-county gaps and urban/rural variation. Line density alone cannot establish access, connectivity, travel times, road condition, capacity, safety, ownership, service quality, or whether mapped segments are usable/public. Road and polygon vintages are not supplied; the population table is for 2024. A midpoint check found {outside_count:,} features ({outside_count/len(roads):.2%}) with {outside_miles:,.0f} mapped miles ({outside_miles/road_proj.mapped_road_miles.sum():.2%}) outside the polygon matching their source county key. We retain the supplied county assignments; these boundary mismatches may slightly affect county totals. Results also depend on source completeness. They support screening and comparison, not an investment decision without local network, condition, demand, and access evidence.
"""
(OUT / "decision_note.md").write_text(note, encoding="utf-8")

print(f"Wrote map.png and map_data.csv for {len(out)} counties; {len(roads):,} road lines")
print(f"density range {vmin:.2f} to {vmax:.2f}; projected county area total {out.county_area_sqmi.sum():.1f} sq mi")
print(f"midpoint QC: {outside_count:,} lines ({outside_miles:,.0f} mi) outside assigned county polygons")
