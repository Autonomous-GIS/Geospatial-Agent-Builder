import os, textwrap
W=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Bound tract population within 5 km of 2024 Pennsylvania PM2.5 sites.

Reads the supplied PA tract GeoPackage, ACS population CSV, and PM2.5 daily
observations; writes population_claim_check.csv beside this script (or to
AGENT_WORKSPACE). The bounds are tract-level spatial bounds, not measured
individual exposures.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd

DATA = Path(os.environ.get("AGENT_DATA_DIR", "../input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", Path(__file__).resolve().parent))
OUT.mkdir(parents=True, exist_ok=True)
BUFFER_M = 5000.0
ANALYSIS_CRS = "EPSG:26917"  # NAD83 / UTM zone 17N; appropriate for Allegheny County.

# Read population/geometry and join by the 11-character Census tract GEOID.
tracts = gpd.read_file(DATA / "tracts_pa.gpkg")
acs = pd.read_csv(DATA / "acs_pa.csv", dtype={"GEOID": str})
tracts["GEOID"] = tracts["GEOID"].astype(str).str.zfill(11)
acs["GEOID"] = acs["GEOID"].astype(str).str.zfill(11)
if tracts.crs is None or not tracts.geometry.is_valid.all():
    raise ValueError("Tract geometries need a defined CRS and valid polygons.")
if acs["GEOID"].duplicated().any():
    raise ValueError("ACS file has duplicate tract GEOIDs.")
tracts["COUNTYFP"] = tracts["COUNTYFP"].astype(str).str.zfill(3)
alle = tracts.loc[tracts["STATEFP"].astype(str).str.zfill(2).eq("42") &
                  tracts["COUNTYFP"].eq("003")].merge(
    acs[["GEOID", "total_population_est"]], on="GEOID", how="left",
    validate="one_to_one")
if alle["total_population_est"].isna().any():
    raise ValueError("Missing ACS population for one or more Allegheny tracts.")
if (alle["total_population_est"] < 0).any():
    raise ValueError("Negative tract population encountered.")
alle = gpd.GeoDataFrame(alle, geometry="geometry", crs=tracts.crs).to_crs(ANALYSIS_CRS)
county_pop = float(alle["total_population_est"].sum())
county_geom = alle.geometry.union_all()

# A qualifying physical site has at least one finite reported PM2.5 value in
# calendar 2024. Deduplicate POCs/observations to state-county-site locations.
obs = pd.read_csv(DATA / "pm25_daily.csv")
obs["date_local"] = pd.to_datetime(obs["date_local"], errors="coerce")
obs["pm25_daily_mean"] = pd.to_numeric(obs["pm25_daily_mean"], errors="coerce")
obs = obs.loc[obs["state_fips"].eq(42) & obs["date_local"].dt.year.eq(2024) &
              np.isfinite(obs["pm25_daily_mean"]) &
              np.isfinite(obs["latitude"]) & np.isfinite(obs["longitude"])].copy()
if obs.empty:
    raise ValueError("No qualifying 2024 Pennsylvania PM2.5 observations.")
sites = (obs.groupby(["state_fips", "county_fips", "site_num"], as_index=False)
         .agg(lon=("longitude", "median"), lat=("latitude", "median"),
              observation_rows=("pm25_daily_mean", "size")))
site_gdf = gpd.GeoDataFrame(
    sites, geometry=gpd.points_from_xy(sites["lon"], sites["lat"]),
    crs="EPSG:4326").to_crs(ANALYSIS_CRS)
site_gdf["county_fips"] = site_gdf["county_fips"].astype(int)
all_site_count = int(len(site_gdf))
county_sites = site_gdf.loc[site_gdf["county_fips"].eq(3)].copy()
if county_sites.empty:
    raise ValueError("No qualifying Allegheny County sites.")
external = site_gdf.loc[~site_gdf["county_fips"].eq(3)].copy()
nearest_external_km = (float(external.geometry.distance(county_geom).min() / 1000)
                       if len(external) else np.nan)

# For each site scope, union 5-km Euclidean buffers. Lower bound counts only
# tracts wholly covered; upper counts all tracts touched by the union. The
# latter permits all tract residents to lie in the touched portion; the former
# guarantees all tract residents are in the buffer (conservative over water).
def bounds(sites_subset):
    catchment = sites_subset.geometry.buffer(BUFFER_M).union_all()
    intersects = alle.geometry.intersects(catchment)
    outside_area = alle.geometry.difference(catchment).area
    # Robust to sub-square-metre topology/overlay slivers.
    fully_covered = outside_area <= np.maximum(1.0, alle.geometry.area * 1e-9)
    return {
        "lower": (float(alle.loc[fully_covered, "total_population_est"].sum()),
                  int(fully_covered.sum()),
                  "Sum population in tracts wholly within the union of 5-km buffers"),
        "upper": (float(alle.loc[intersects, "total_population_est"].sum()),
                  int(intersects.sum()),
                  "Sum population in tracts intersecting the union of 5-km buffers"),
    }

rows = []
for scope, subset in [("All Pennsylvania sites (primary; includes outside-county sites)", site_gdf),
                      ("Allegheny County sites only (sensitivity)", county_sites)]:
    site_num = int(len(subset))
    for bound, (pop, ntracts, method) in bounds(subset).items():
        rows.append({
            "site_scope": scope,
            "bound": bound,
            "population_people": int(round(pop)),
            "allegheny_population_denominator": int(round(county_pop)),
            "share_of_county_population_pct": round(100 * pop / county_pop, 3),
            "tracts_counted": ntracts,
            "tracts_in_county": int(len(alle)),
            "qualifying_sites_in_scope": site_num,
            "qualifying_pa_sites_total": all_site_count,
            "qualifying_sites_outside_allegheny": int(len(external)),
            "nearest_outside_site_to_county_km": round(nearest_external_km, 3),
            "distance_method": "Straight-line Euclidean, 5,000 m buffer, EPSG:26917",
            "population_method": method,
            "population_input": "acs_pa.csv total_population_est (reference year not stated in supplied file)",
            "monitor_input": "pm25_daily.csv; finite PM2.5 records dated 2024; unique state/county/site",
        })

result = pd.DataFrame(rows)
outfile = OUT / "population_claim_check.csv"
result.to_csv(outfile, index=False)
print(f"Wrote {outfile}")
print(result[["site_scope", "bound", "population_people", "share_of_county_population_pct",
              "tracts_counted", "qualifying_sites_in_scope", "nearest_outside_site_to_county_km"]].to_string(index=False))
'''
open(os.path.join(W,'analysis.py'),'w').write(script)
print(os.path.join(W,'analysis.py'))