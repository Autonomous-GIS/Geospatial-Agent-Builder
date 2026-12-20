import os, textwrap, json
W=os.environ['AGENT_WORKSPACE']
os.makedirs(W,exist_ok=True)
script=r'''#!/usr/bin/env python3
"""Check a 5-km PM2.5 monitor-proximity claim for Allegheny County, PA.

Inputs are read-only files in AGENT_DATA_DIR; outputs go to AGENT_WORKSPACE.
A tract is a conservative lower-bound unit only if all its mapped land area is
inside the union of monitor buffers; any intersecting tract contributes to the
upper bound. Areal interpolation is shown only as a non-bound scenario.
"""
from pathlib import Path
import os
import pandas as pd
import geopandas as gpd
from shapely.ops import unary_union

DATA = Path(os.environ.get("AGENT_DATA_DIR", "../input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", "."))
OUT.mkdir(parents=True, exist_ok=True)
RADIUS_M = 5_000
TARGET_STATE = "42"  # Pennsylvania
TARGET_COUNTY = "003"  # Allegheny
PROJECTED_CRS = "EPSG:26917"  # UTM 17N, appropriate for western Pennsylvania

# Read tract polygons and join provided tract-level population estimates.
tracts = gpd.read_file(DATA / "tracts_pa.gpkg")
tracts["GEOID"] = tracts["GEOID"].astype(str).str.zfill(11)
acs = pd.read_csv(DATA / "acs_pa.csv", dtype={"GEOID": str})
acs["GEOID"] = acs["GEOID"].str.zfill(11)
tracts = tracts.merge(
    acs[["GEOID", "total_population_est"]], on="GEOID", how="left",
    validate="one_to_one"
)
if tracts["total_population_est"].isna().any():
    raise ValueError("Some PA tracts lack a population estimate")
tracts = tracts[(tracts["STATEFP"] == TARGET_STATE) &
                (tracts["COUNTYFP"] == TARGET_COUNTY)].to_crs(PROJECTED_CRS)
if tracts.empty:
    raise ValueError("No Allegheny County tract geometries found")

# A station qualifies if it has at least one non-null PM2.5 record in 2024.
# Include all Pennsylvania counties, not just Allegheny. POC channels are
# collapsed to one physical station (state/county/site number).
obs = pd.read_csv(DATA / "pm25_daily.csv", parse_dates=["date_local"])
obs = obs[(obs["date_local"].dt.year == 2024) &
          (obs["state_fips"].astype(int) == int(TARGET_STATE)) &
          obs["pm25_daily_mean"].notna() & obs["latitude"].notna() &
          obs["longitude"].notna()].copy()
keys = ["state_fips", "county_fips", "site_num"]
stations = (obs.groupby(keys, as_index=False)
            .agg(latitude=("latitude", "median"), longitude=("longitude", "median"),
                 n_records=("pm25_daily_mean", "size")))
station_points = gpd.GeoDataFrame(
    stations,
    geometry=gpd.points_from_xy(stations["longitude"], stations["latitude"]),
    crs="EPSG:4326"
).to_crs(PROJECTED_CRS)

# Keep all PA stations in the analysis; distant buffers simply do not intersect
# the target. Union prevents double-counting overlapping monitor buffers.
site_buffers = list(station_points.geometry.buffer(RADIUS_M))
buffer_union = unary_union(site_buffers)
tract_geoms = tracts.geometry
intersects = tract_geoms.apply(lambda geom: geom.intersection(buffer_union).area > 0)
fully_inside = tract_geoms.apply(buffer_union.covers)
area_fraction = tract_geoms.intersection(buffer_union).area / tract_geoms.area
pop = tracts["total_population_est"].astype(float)
total_pop = int(round(pop.sum()))
lower = int(round(pop[fully_inside].sum()))
upper = int(round(pop[intersects].sum()))
area_proxy = int(round((pop * area_fraction).sum()))

# Which station buffers actually touch Allegheny tract land? Also find nearest
# valid out-of-county station to the county polygon, regardless of buffer hit.
county_geom = unary_union(list(tract_geoms))
station_points["county_fips_int"] = station_points["county_fips"].astype(int)
touch = station_points.geometry.buffer(RADIUS_M).apply(
    lambda geom: geom.intersects(county_geom)
)
within_county = station_points["county_fips_int"].eq(int(TARGET_COUNTY))
external = station_points.loc[~within_county].copy()
if external.empty:
    nearest_external_m = float("nan")
    nearest_external_key = "none"
else:
    external["dist_m"] = external.geometry.distance(county_geom)
    nearest = external.loc[external["dist_m"].idxmin()]
    nearest_external_m = float(nearest["dist_m"])
    nearest_external_key = (
        f"42-{int(nearest['county_fips_int']):03d}-{int(nearest['site_num'])}"
    )
external_touch_count = int((touch & ~within_county).sum())

rows = [
    ("allegheny_population_estimate", total_pop, "people",
     "Sum of provided tract total_population_est estimates; denominator."),
    ("pa_2024_valid_pm25_stations", len(station_points), "stations",
     "Distinct PA state/county/site IDs with >=1 nonmissing 2024 PM2.5 record."),
    ("allegheny_2024_valid_pm25_stations", int(within_county.sum()), "stations",
     "Distinct qualifying stations coded to Allegheny County."),
    ("stations_outside_county_with_5km_buffer_touching_tracts", external_touch_count, "stations",
     "Qualifying non-Allegheny PA stations whose 5-km buffer intersects Allegheny tract land."),
    ("nearest_outside_station_id", nearest_external_key, "state-county-site",
     "Nearest qualifying out-of-county station; FIPS components are zero-padded."),
    ("nearest_outside_station_distance", round(nearest_external_m / 1000, 3), "km",
     "Planar UTM distance from nearest out-of-county station point to Allegheny tract union."),
    ("tracts_fully_inside_monitor_buffers", int(fully_inside.sum()), "tracts",
     "Entire tract geometry covered by union of 5-km buffers; lower-bound units."),
    ("tracts_intersecting_monitor_buffers", int(intersects.sum()), "tracts",
     "Positive-area intersection with union of 5-km buffers; upper-bound units."),
    ("population_lower_bound", lower, "people",
     "Population in fully covered tracts; conservative bound with unknown within-tract locations."),
    ("population_upper_bound", upper, "people",
     "Population in any intersecting tract; conservative bound with unknown within-tract locations."),
    ("population_areal_interpolation_proxy", area_proxy, "people",
     "Tract population multiplied by buffer-intersected tract area fraction; uniform-density assumption, not a bound."),
    ("population_lower_bound_share", round(100 * lower / total_pop, 1), "percent",
     "Lower bound as a share of Allegheny population estimate."),
    ("population_upper_bound_share", round(100 * upper / total_pop, 1), "percent",
     "Upper bound as a share of Allegheny population estimate."),
    ("population_areal_proxy_share", round(100 * area_proxy / total_pop, 1), "percent",
     "Areal interpolation proxy as a share; not a bound."),
]
pd.DataFrame(rows, columns=["metric", "value", "units", "definition"]).to_csv(
    OUT / "population_claim_check.csv", index=False
)
print(f"Wrote {OUT / 'population_claim_check.csv'}")
print(f"Bounds: {lower:,}–{upper:,}; area proxy {area_proxy:,}; "
      f"PA stations {len(station_points)}, county stations {int(within_county.sum())}, "
      f"external buffer contacts {external_touch_count}.")
'''
open(os.path.join(W,'analysis.py'),'w').write(script)
