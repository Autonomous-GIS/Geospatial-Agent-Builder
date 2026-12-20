import os, textwrap
work=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Screen King County, WA census tracts for nearby recorded hospital capacity.

Run with AGENT_DATA_DIR and AGENT_WORKSPACE set. Uses only local input files.
Distances are planar in EPSG:32610 from an interior representative point;
10 km is an explicit screening radius, not a modeled travel-time catchment.
"""
import os
import numpy as np
import pandas as pd
import geopandas as gpd

DATA = os.environ["AGENT_DATA_DIR"]
OUT = os.environ["AGENT_WORKSPACE"]
RADIUS_M = 10_000.0

tracts = gpd.read_file(os.path.join(DATA, "tracts_wa.gpkg"))
acs = pd.read_csv(os.path.join(DATA, "acs_wa.csv"), dtype={"GEOID": str})
hosp = pd.read_csv(os.path.join(DATA, "hospitals.csv"))

# King County is Washington state FIPS 53, county FIPS 033.
tracts["GEOID"] = tracts["GEOID"].astype(str).str.zfill(11)
king = tracts[(tracts["STATEFP"].astype(str).str.zfill(2) == "53") &
              (tracts["COUNTYFP"].astype(str).str.zfill(3) == "033")].copy()
acs["GEOID"] = acs["GEOID"].astype(str).str.zfill(11)
king = king.merge(acs[["GEOID", "total_population_est"]], on="GEOID", how="left", validate="one_to_one")
if king["total_population_est"].isna().any():
    raise ValueError("Missing ACS population for one or more King County tracts")

# Use only recorded OPEN Washington facilities, including adjacent counties.
hosp = hosp[(hosp["state"].astype(str).str.upper() == "WA") &
            (hosp["status"].astype(str).str.upper() == "OPEN") &
            hosp["latitude"].notna() & hosp["longitude"].notna()].copy()
if hosp.empty:
    raise ValueError("No usable OPEN Washington hospital records")
hosp["beds"] = pd.to_numeric(hosp["beds"], errors="coerce")

# Local projected distances; representative points are guaranteed inside tract polygons.
tract_m = king.to_crs("EPSG:32610")
tract_m["screen_point"] = tract_m.geometry.representative_point()
hosp_gdf = gpd.GeoDataFrame(hosp, geometry=gpd.points_from_xy(hosp.longitude, hosp.latitude), crs="EPSG:4326").to_crs("EPSG:32610")
points = tract_m["screen_point"].tolist()
facility_points = hosp_gdf.geometry.tolist()
rows = []
for idx, point in zip(tract_m.index, points):
    distances = np.array([point.distance(fp) for fp in facility_points], dtype=float)
    nearby = distances <= RADIUS_M
    nearest = distances.min() if len(distances) else np.nan
    local = hosp_gdf.loc[nearby]
    n_open = int(nearby.sum())
    known_beds = local["beds"].dropna()
    beds_sum = float(known_beds.sum()) if len(known_beds) else (0.0 if n_open == 0 else np.nan)
    pop = float(tract_m.loc[idx, "total_population_est"])
    per10k = beds_sum / pop * 10000.0 if pop > 0 and not np.isnan(beds_sum) else np.nan
    geom = tract_m.loc[idx, "geometry"]
    rows.append({
        "GEOID": tract_m.loc[idx, "GEOID"],
        "tract_name": tract_m.loc[idx, "NAMELSAD"],
        "population_est": int(pop) if pop.is_integer() else pop,
        "land_area_km2": float(geom.area / 1e6),
        "open_facilities_within_10km": n_open,
        "nearest_open_facility_km": float(nearest / 1000.0),
        "known_beds_within_10km": beds_sum,
        "facilities_with_missing_beds_within_10km": int(local["beds"].isna().sum()),
        "known_beds_per_10000_population_10km": per10k,
    })

out = pd.DataFrame(rows)
# Rank only numeric observations: missing recorded bed data remains explicitly unknown.
out["capacity_indicator_rank_lowest_first"] = out["known_beds_per_10000_population_10km"].rank(method="min", ascending=True, na_option="keep").astype("Int64")
out = out.sort_values(["known_beds_per_10000_population_10km", "GEOID"], na_position="last").reset_index(drop=True)
cols = ["GEOID", "tract_name", "population_est", "land_area_km2", "open_facilities_within_10km",
        "nearest_open_facility_km", "known_beds_within_10km",
        "facilities_with_missing_beds_within_10km", "known_beds_per_10000_population_10km",
        "capacity_indicator_rank_lowest_first"]
out[cols].to_csv(os.path.join(OUT, "results.csv"), index=False, float_format="%.4f")
print(f"Wrote {len(out)} King County tracts; {len(hosp)} OPEN WA facilities considered; radius={RADIUS_M/1000:g} km")
'''
open(os.path.join(work,'analysis.py'),'w').write(script)
print('wrote',os.path.join(work,'analysis.py'))