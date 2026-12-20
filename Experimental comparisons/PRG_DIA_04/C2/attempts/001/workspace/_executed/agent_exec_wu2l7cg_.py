import os, pathlib, textwrap
W=pathlib.Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Link Centre County, PA Census tract internal points to recorded OPEN hospitals.

Uses the supplied ACS population estimate, tract internal-point coordinates, and
all recorded OPEN hospital locations. Distances are WGS84 ellipsoidal geodesics;
all hospital-tract pairs at <= 10,000 m are retained (not nearest-only).
"""
from __future__ import annotations
import os
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
from pyproj import Geod

DATA_DIR = Path(os.environ.get("AGENT_DATA_DIR", "../input"))
OUT_DIR = Path(os.environ.get("AGENT_WORKSPACE", "."))
CUTOFF_M = 10_000.0
OUT_DIR.mkdir(parents=True, exist_ok=True)

tracts = gpd.read_file(DATA_DIR / "tracts_pa.gpkg")
acs = pd.read_csv(DATA_DIR / "acs_pa.csv", dtype={"GEOID": "string"})
hospitals = pd.read_csv(DATA_DIR / "hospitals.csv")

# Centre County FIPS 42027; preserve tract GEOIDs as 11-character strings.
tracts["GEOID"] = tracts["GEOID"].astype("string").str.zfill(11)
centre = tracts.loc[(tracts["STATEFP"].astype(str).str.zfill(2) == "42") &
                    (tracts["COUNTYFP"].astype(str).str.zfill(3) == "027")].copy()
acs["GEOID"] = acs["GEOID"].astype("string").str.zfill(11)
acs["total_population_est"] = pd.to_numeric(acs["total_population_est"], errors="coerce")
if centre.empty or centre["GEOID"].duplicated().any():
    raise ValueError("Centre County tracts absent or GEOID is not unique")
if acs["GEOID"].duplicated().any():
    raise ValueError("ACS GEOID is not unique")
centre = centre.merge(acs[["GEOID", "total_population_est"]], on="GEOID", how="left", validate="one_to_one")
if centre["total_population_est"].isna().any():
    raise ValueError("Missing ACS population for one or more Centre County tracts")
if centre["INTPTLAT"].isna().any() or centre["INTPTLON"].isna().any():
    raise ValueError("Missing tract internal-point coordinates")

# OPEN is the recorded facility status; do not restrict to Centre County because
# a facility in another county/state could be within the spatial cutoff.
hospitals["latitude"] = pd.to_numeric(hospitals["latitude"], errors="coerce")
hospitals["longitude"] = pd.to_numeric(hospitals["longitude"], errors="coerce")
open_hosp = hospitals.loc[hospitals["status"].astype("string").str.strip().str.upper().eq("OPEN")].copy()
coord_ok = (open_hosp["latitude"].between(-90, 90) & open_hosp["longitude"].between(-180, 180))
open_hosp = open_hosp.loc[coord_ok].copy()
if open_hosp["hospital_id"].duplicated().any():
    raise ValueError("Hospital IDs are not unique among usable OPEN records")

# Census INTPTLAT/INTPTLON is used as a single representative point, not the
# tract polygon centroid or an assertion about residents' within-tract locations.
def numeric_coord(series):
    return pd.to_numeric(series.astype(str).str.replace("+", "", regex=False), errors="coerce")
centre["point_lat"] = numeric_coord(centre["INTPTLAT"])
centre["point_lon"] = numeric_coord(centre["INTPTLON"])
if centre[["point_lat", "point_lon"]].isna().any().any():
    raise ValueError("Cannot parse tract internal-point coordinates")

geod = Geod(ellps="WGS84")
pair_rows = []
# Exact all-pairs calculation; no nearest-only selection and no spatial-index
# bounding-box approximation. Threshold is inclusive.
for tract in centre.itertuples(index=False):
    lat, lon = float(tract.point_lat), float(tract.point_lon)
    _, _, distances_m = geod.inv(
        np.full(len(open_hosp), lon), np.full(len(open_hosp), lat),
        open_hosp["longitude"].to_numpy(dtype=float),
        open_hosp["latitude"].to_numpy(dtype=float))
    for pos in np.flatnonzero(distances_m <= CUTOFF_M):
        hospital = open_hosp.iloc[int(pos)]
        pair_rows.append({
            "GEOID": tract.GEOID,
            "hospital_id": str(hospital["hospital_id"]),
            "facility_name": str(hospital["name"]),
            "facility_type": str(hospital["type"]),
            "facility_county": str(hospital["county"]),
            "distance_km": float(distances_m[pos]) / 1000.0,
        })
pairs = pd.DataFrame(pair_rows, columns=["GEOID", "hospital_id", "facility_name", "facility_type", "facility_county", "distance_km"])
if pairs.duplicated(["GEOID", "hospital_id"]).any():
    raise AssertionError("Duplicate tract-hospital relationship")

# Recheck every emitted pair with a scalar geodesic calculation and the inclusive cutoff.
lookup = open_hosp.set_index("hospital_id", drop=False)
tract_lookup = centre.set_index("GEOID")
for pair in pairs.itertuples(index=False):
    tr, hp = tract_lookup.loc[pair.GEOID], lookup.loc[int(pair.hospital_id)]
    _, _, d = geod.inv(float(tr.point_lon), float(tr.point_lat), float(hp.longitude), float(hp.latitude))
    if d > CUTOFF_M + 1e-7 or abs(d / 1000 - pair.distance_km) > 1e-9:
        raise AssertionError("Emitted pair failed exact distance QA")

if len(pairs):
    pairs = pairs.sort_values(["GEOID", "distance_km", "hospital_id"], kind="stable")
    grouped = pairs.groupby("GEOID", sort=False)
    summaries = grouped.agg(
        n_open_hospitals_within_10km=("hospital_id", "nunique"),
        nearest_hospital_distance_km=("distance_km", "min"),
        nearby_hospital_ids=("hospital_id", lambda s: ";".join(s.astype(str))),
        nearby_facilities=("hospital_id", lambda s: ""),
    )
    # Human-readable facility list retains IDs because source names can be generic.
    facility_text = pairs.assign(
        facility_label=pairs.apply(lambda r: f"{r.hospital_id}: {r.facility_name} [{r.facility_type}, {r.facility_county}] ({r.distance_km:.3f} km)", axis=1)
    ).groupby("GEOID", sort=False)["facility_label"].apply(lambda s: "; ".join(s))
    summaries["nearby_facilities"] = facility_text
else:
    summaries = pd.DataFrame(columns=["n_open_hospitals_within_10km", "nearest_hospital_distance_km", "nearby_hospital_ids", "nearby_facilities"])

result = centre[["GEOID", "NAME", "NAMELSAD", "total_population_est"]].copy()
result = result.merge(summaries, left_on="GEOID", right_index=True, how="left", validate="one_to_one")
result["n_open_hospitals_within_10km"] = result["n_open_hospitals_within_10km"].fillna(0).astype(int)
result["nearby_hospital_ids"] = result["nearby_hospital_ids"].fillna("")
result["nearby_facilities"] = result["nearby_facilities"].fillna("")
result["linked_tract_population_est"] = np.where(result["n_open_hospitals_within_10km"] > 0, result["total_population_est"], 0)
result["relationship_population_est"] = result["total_population_est"] * result["n_open_hospitals_within_10km"]
result["multiple_link_excess_population_est"] = (result["total_population_est"] * (result["n_open_hospitals_within_10km"] - 1).clip(lower=0))
result = result.rename(columns={"NAME": "tract_name"})
result.to_csv(OUT_DIR / "results.csv", index=False, float_format="%.6f")

# Reconciliation/validation checks.
assert len(result) == len(centre) and result["GEOID"].is_unique
assert int(result["n_open_hospitals_within_10km"].sum()) == len(pairs)
assert int(result["linked_tract_population_est"].sum() + result.loc[result.n_open_hospitals_within_10km.eq(0), "total_population_est"].sum()) == int(result["total_population_est"].sum())
assert abs(result["relationship_population_est"].sum() - result["linked_tract_population_est"].sum() - result["multiple_link_excess_population_est"].sum()) < 1e-8
assert (pairs["distance_km"] <= 10.0).all()
print(f"tracts={len(result)} county_population={result.total_population_est.sum():.0f} "
      f"open_hospitals_with_valid_coords={len(open_hosp)} pairs={len(pairs)} "
      f"linked_tracts={(result.n_open_hospitals_within_10km > 0).sum()} "
      f"unmatched_tracts={(result.n_open_hospitals_within_10km == 0).sum()} "
      f"unique_linked_population={result.linked_tract_population_est.sum():.0f} "
      f"relationship_population={result.relationship_population_est.sum():.0f} "
      f"multiple_link_excess={result.multiple_link_excess_population_est.sum():.0f}")
'''
(W/'analysis.py').write_text(script)
print(W/'analysis.py',len(script))