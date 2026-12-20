#!/usr/bin/env python3
"""Link Centre County PA Census tract internal points to OPEN hospitals within 10 km.

Inputs: tracts_pa.gpkg, acs_pa.csv, hospitals.csv in AGENT_DATA_DIR.
Output: results.csv in AGENT_WORKSPACE (one row per tract; matching hospital IDs/names
are semicolon-delimited, with facility count and population totals at both grains).
"""
from pathlib import Path
import os
import pandas as pd
import geopandas as gpd

DATA_DIR = Path(os.environ.get("AGENT_DATA_DIR", "input"))
OUT_DIR = Path(os.environ.get("AGENT_WORKSPACE", "."))
OUT_DIR.mkdir(parents=True, exist_ok=True)
DISTANCE_M = 10_000
PROJECTED_CRS = "EPSG:32618"  # UTM zone 18N; meters, appropriate for Centre County PA

tracts = gpd.read_file(DATA_DIR / "tracts_pa.gpkg")
acs = pd.read_csv(DATA_DIR / "acs_pa.csv", dtype={"GEOID": "string"})
hospitals = pd.read_csv(DATA_DIR / "hospitals.csv", dtype={"hospital_id": "string"})

# Select Centre County (state 42, county 027) and use Census Bureau's published
# internal point coordinates, not polygon centroids which may fall outside a tract.
tracts["GEOID"] = tracts["GEOID"].astype("string").str.zfill(11)
tracts["STATEFP"] = tracts["STATEFP"].astype("string").str.zfill(2)
tracts["COUNTYFP"] = tracts["COUNTYFP"].astype("string").str.zfill(3)
tracts = tracts.loc[(tracts.STATEFP == "42") & (tracts.COUNTYFP == "027")].copy()
if tracts.empty:
    raise ValueError("No Centre County tract geometries found (FIPS 42027).")
if tracts.GEOID.duplicated().any():
    raise ValueError("Duplicate tract GEOIDs in geometry source.")

acs["GEOID"] = acs["GEOID"].astype("string").str.zfill(11)
acs_county = acs.loc[(acs["state"] == 42) & (acs["county"] == 27), ["GEOID", "total_population_est"]]
if acs_county.GEOID.duplicated().any():
    raise ValueError("Duplicate Centre County ACS GEOIDs.")
tracts = tracts.merge(acs_county, on="GEOID", how="left", validate="one_to_one")
if tracts.total_population_est.isna().any():
    missing = tracts.loc[tracts.total_population_est.isna(), "GEOID"].tolist()
    raise ValueError(f"Missing ACS population estimates for tracts: {missing}")

# Census internal point fields are decimal-degree coordinates in the tract source.
tracts["INTPTLAT"] = pd.to_numeric(tracts["INTPTLAT"], errors="coerce")
tracts["INTPTLON"] = pd.to_numeric(tracts["INTPTLON"], errors="coerce")
if tracts[["INTPTLAT", "INTPTLON"]].isna().any().any():
    raise ValueError("Missing Census internal point coordinates.")
tract_points = gpd.GeoDataFrame(
    tracts[["GEOID", "NAME", "total_population_est"]].copy(),
    geometry=gpd.points_from_xy(tracts.INTPTLON, tracts.INTPTLAT), crs="EPSG:4326"
).to_crs(PROJECTED_CRS)

# Use every recorded OPEN facility with valid coordinates, regardless of county;
# the 10 km spatial criterion determines whether it qualifies.
hospitals["status_norm"] = hospitals["status"].astype("string").str.strip().str.upper()
hospitals["latitude"] = pd.to_numeric(hospitals["latitude"], errors="coerce")
hospitals["longitude"] = pd.to_numeric(hospitals["longitude"], errors="coerce")
open_h = hospitals.loc[
    hospitals.status_norm.eq("OPEN") & hospitals.latitude.between(-90, 90) & hospitals.longitude.between(-180, 180)
].copy()
if open_h.hospital_id.isna().any():
    raise ValueError("An OPEN hospital has a missing hospital_id.")
# Duplicate records under one ID make facility counts ambiguous; reject rather than
# silently count or discard them.
if open_h.hospital_id.duplicated().any():
    raise ValueError("Duplicate hospital IDs among OPEN hospital records.")
hospital_points = gpd.GeoDataFrame(
    open_h[["hospital_id", "name", "beds", "type", "county", "state"]].copy(),
    geometry=gpd.points_from_xy(open_h.longitude, open_h.latitude), crs="EPSG:4326"
).to_crs(PROJECTED_CRS)

# Exact projected point distances: one relationship per (tract GEOID, hospital ID),
# including the 10,000 m boundary. Coordinates are point-to-point, not access routes.
links = []
for tr in tract_points.itertuples():
    for hosp in hospital_points.itertuples():
        dist_m = tr.geometry.distance(hosp.geometry)
        if dist_m <= DISTANCE_M:
            links.append({
                "GEOID": tr.GEOID,
                "hospital_id": hosp.hospital_id,
                "hospital_name": hosp.name,
                "hospital_type": hosp.type,
                "hospital_county": hosp.county,
                "hospital_state": hosp.state,
                "distance_m": dist_m,
            })
link_df = pd.DataFrame(links, columns=["GEOID", "hospital_id", "hospital_name", "hospital_type", "hospital_county", "hospital_state", "distance_m"])
if not link_df.empty and link_df.duplicated(["GEOID", "hospital_id"]).any():
    raise AssertionError("Duplicate tract-facility relationship.")

# Long-form output: one row per tract-hospital relationship, plus one row for
# every unmatched tract. Tract summaries (population and facility count) repeat
# across relationship rows; relationship_population_est is the population counted
# once per matching facility (zero on unmatched-tract placeholder rows).
rows = []
for tr in tract_points.itertuples():
    matches = link_df.loc[link_df.GEOID.eq(tr.GEOID)].sort_values(["distance_m", "hospital_id"]) if not link_df.empty else link_df
    n = len(matches)
    if n:
        for match in matches.itertuples():
            rows.append({
                "GEOID": tr.GEOID,
                "tract_name": tr.NAME,
                "tract_population_est": tr.total_population_est,
                "open_hospital_count_within_10km": n,
                "hospital_id": match.hospital_id,
                "hospital_name": match.hospital_name,
                "hospital_type": match.hospital_type,
                "hospital_county": match.hospital_county,
                "hospital_state": match.hospital_state,
                "distance_m": match.distance_m,
                "relationship_population_est": tr.total_population_est,
            })
    else:
        rows.append({
            "GEOID": tr.GEOID,
            "tract_name": tr.NAME,
            "tract_population_est": tr.total_population_est,
            "open_hospital_count_within_10km": 0,
            "hospital_id": pd.NA,
            "hospital_name": pd.NA,
            "hospital_type": pd.NA,
            "hospital_county": pd.NA,
            "hospital_state": pd.NA,
            "distance_m": pd.NA,
            "relationship_population_est": 0,
        })
result = pd.DataFrame(rows).sort_values(["GEOID", "distance_m", "hospital_id"], na_position="last")
result.to_csv(OUT_DIR / "results.csv", index=False, float_format="%.3f")

# Diagnostics and auditable grain comparison, calculated only over covered tracts.
tract_summary = result.drop_duplicates("GEOID")
covered = tract_summary.open_hospital_count_within_10km.gt(0)
tract_level_covered_population = tract_summary.loc[covered, "tract_population_est"].sum()
relationship_level_population = result.relationship_population_est.sum()
print(f"tracts={len(tract_summary)} links={len(link_df)} covered_tracts={int(covered.sum())}")
print(f"open_facilities_in_10km_links={link_df.hospital_id.nunique() if not link_df.empty else 0}")
print(f"covered_tract_population_once={tract_level_covered_population:.0f}")
print(f"relationship_level_population={relationship_level_population:.0f}")
print(f"duplicate_counting_difference={relationship_level_population-tract_level_covered_population:.0f}")
print(f"all_tract_population={tract_summary.tract_population_est.sum():.0f}")
print(f"uncovered_tracts={int((~covered).sum())}")
