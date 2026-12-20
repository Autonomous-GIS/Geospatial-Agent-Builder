#!/usr/bin/env python3
"""Rebuild the King County OPEN hospital inventory and decision audit.
Inputs are read-only files in AGENT_DATA_DIR; outputs go to AGENT_WORKSPACE.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
from scipy.spatial.distance import cdist

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)
GPKG = OUT / "facilities.gpkg"
AUDIT = OUT / "audit.csv"

# Read identifiers as strings so leading zeros are retained.
source = pd.read_csv(DATA / "hospitals.csv",
                     dtype={"hospital_id": "string", "county_fips": "string"})
source.insert(0, "source_row", np.arange(1, len(source) + 1, dtype=np.int64))
# The inventory estimand is source records marked OPEN and attributed to King
# County, WA, FIPS 53033; it is not a claim of independently verified operations.
mask = (source["state"].eq("WA") & source["county"].str.casefold().eq("king") &
        source["county_fips"].eq("53033") & source["status"].eq("OPEN"))
selected = source.loc[mask].copy().reset_index(drop=True)
selected["record_id"] = selected["source_row"].map(lambda n: f"srcrow_{int(n):06d}")
# Input IDs are unique in the target subset; they are provisional identity keys,
# not registry-verified facility identities.
selected["candidate_facility_id"] = selected["hospital_id"].astype("string")
selected["identity_basis"] = "unique_source_hospital_id_unverified"
selected["capacity_status"] = np.where(selected["beds"].notna(), "known", "unknown")
selected["beds_missing"] = selected["beds"].isna()

# Validate jurisdiction using the supplied county polygon (EPSG:4326).
counties = gpd.read_file(DATA / "counties.geojson")
king = counties.loc[counties["GEOID"].astype(str).eq("53033")]
if len(king) != 1:
    raise ValueError(f"Expected one King County polygon; found {len(king)}")
records = gpd.GeoDataFrame(selected,
    geometry=gpd.points_from_xy(selected["longitude"], selected["latitude"]),
    crs="EPSG:4326")
king_geom = king.to_crs("EPSG:4326").geometry.iloc[0]
records["point_in_county"] = records.geometry.apply(king_geom.covers)
# Keep the source county/FIPS filter as the population definition; flag, do not
# silently drop, any location that fails the independent spatial check.

# Exact coordinate groups are map-location groups only, never identity merges.
exact_keys = list(zip(records.geometry.x, records.geometry.y))
exact_code_map = {key: i + 1 for i, key in enumerate(sorted(set(exact_keys)))}
records["exact_location_group"] = [f"xy_{exact_code_map[key]:03d}" for key in exact_keys]
records["exact_group_size"] = records.groupby("exact_location_group")["record_id"].transform("size").astype(int)

# Proximity sensitivity: connected components of point pairs <= 100 m in
# NAD83 / UTM zone 10N. Connected components are a screening convention and
# can be transitive; they do not establish common facility identity.
metric = records.to_crs("EPSG:26910")
xy = np.array([(p.x, p.y) for p in metric.geometry])
n = len(records)
parent = list(range(n))
def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x
def union(a, b):
    ra, rb = find(a), find(b)
    if ra != rb:
        parent[max(ra, rb)] = min(ra, rb)
if n:
    distances = cdist(xy, xy)
    for i in range(n):
        for j in range(i + 1, n):
            if distances[i, j] <= 100.0:
                union(i, j)
components = {}
for i in range(n):
    components.setdefault(find(i), []).append(i)
# Deterministic group numbering follows earliest original row.
ordered_components = sorted(components.values(), key=lambda ix: int(records.iloc[min(ix)]["source_row"]))
near_ids = {}
for k, ix in enumerate(ordered_components, 1):
    for i in ix:
        near_ids[i] = f"near100_{k:03d}"
records["near100m_location_group"] = [near_ids[i] for i in range(n)]
records["near100m_group_size"] = records.groupby("near100m_location_group")["record_id"].transform("size").astype(int)

# Location-pair review detail: all pairs up to 250 m, not only 100 m matches.
pair_rows = []
if n:
    for i in range(n):
        for j in range(i + 1, n):
            d = float(distances[i, j])
            if d <= 250.0:
                a, b = records.iloc[i], records.iloc[j]
                pair_rows.append({
                    "audit_type": "near_location_pair", "scenario": "pairwise_screen",
                    "rule": "metric_distance_m", "count": 2,
                    "record_id_a": a.record_id, "record_id_b": b.record_id,
                    "hospital_id_a": a.hospital_id, "hospital_id_b": b.hospital_id,
                    "name_a": a["name"], "name_b": b["name"],
                    "distance_m": round(d, 2), "beds_a": a.beds, "beds_b": b.beds,
                    "unknown_beds_a": bool(pd.isna(a.beds)),
                    "unknown_beds_b": bool(pd.isna(b.beds)),
                    "note": "proximity is not evidence of duplicate facility identity"
                })

# Capacity summaries preserve unknowns. Known-bed sum is a sum of reported
# values only; it is not occupancy or beds currently available.
N = len(records)
known = int(records.beds.notna().sum())
unknown = N - known
reported_sum = float(records.beds.sum(min_count=1)) if known else np.nan
exact_groups = int(records.exact_location_group.nunique())
near_groups = int(records.near100m_location_group.nunique())
unique_ids = int(records.hospital_id.nunique(dropna=True))
# Max-one-record-per-group is only a deliberately strong deduplication proxy.
def per_group_capacity(group_col):
    vals = records.groupby(group_col)["beds"].max()
    return int(vals.notna().sum()), int(vals.isna().sum()), float(vals.sum(min_count=1))
exact_known_groups, exact_unknown_groups, exact_max_sum = per_group_capacity("exact_location_group")
near_known_groups, near_unknown_groups, near_max_sum = per_group_capacity("near100m_location_group")
summary = [
    {"audit_type":"scenario", "scenario":"source_records_conservative", "rule":"one row per source record; distinct source IDs as provisional candidate IDs", "record_count":N, "candidate_facility_count":unique_ids, "location_group_count":N, "records_with_known_beds":known, "original_unknown_records":unknown, "remaining_unknown_records":unknown, "unknown_share":unknown/N if N else np.nan, "known_beds_sum":reported_sum, "max_one_record_per_group_beds":reported_sum, "note":"facility identities not independently verified"},
    {"audit_type":"scenario", "scenario":"exact_coordinate_location_groups", "rule":"exact latitude-longitude equality; location count only", "record_count":N, "candidate_facility_count":unique_ids, "location_group_count":exact_groups, "records_with_known_beds":known, "original_unknown_records":unknown, "remaining_unknown_records":unknown, "unknown_share":unknown/N if N else np.nan, "known_beds_sum":reported_sum, "max_one_record_per_group_beds":exact_max_sum, "note":"exact coordinate groups do not imply duplicate facilities"},
    {"audit_type":"scenario", "scenario":"within_100m_location_groups", "rule":"connected components at <=100 m; location proxy, not verified facility count", "record_count":N, "candidate_facility_count":unique_ids, "location_group_count":near_groups, "records_with_known_beds":known, "original_unknown_records":unknown, "remaining_unknown_records":unknown, "unknown_share":unknown/N if N else np.nan, "known_beds_sum":reported_sum, "max_one_record_per_group_beds":near_max_sum, "note":"max-per-group is a sensitivity proxy, not a validated capacity total"},
    {"audit_type":"scenario", "scenario":"known_capacity_records_only", "rule":"exclude records with unknown beds from capacity analysis", "record_count":known, "candidate_facility_count":int(records.loc[records.beds.notna(),"hospital_id"].nunique()), "location_group_count":int(records.loc[records.beds.notna(),"exact_location_group"].nunique()), "records_with_known_beds":known, "original_unknown_records":unknown, "remaining_unknown_records":0, "unknown_share":0.0, "known_beds_sum":reported_sum, "max_one_record_per_group_beds":reported_sum, "note":"complete-case restriction drops unknown facilities; sum is not an all-facility total"},
    {"audit_type":"scenario", "scenario":"zero_impute_unknown_for_demonstration_only", "rule":"replace each missing beds value with 0 (not recommended)", "record_count":N, "candidate_facility_count":unique_ids, "location_group_count":N, "records_with_known_beds":N, "original_unknown_records":unknown, "remaining_unknown_records":0, "unknown_share":unknown/N if N else np.nan, "known_beds_sum":reported_sum, "max_one_record_per_group_beds":reported_sum, "note":"sum does not change, but unknown becomes falsely represented as zero/complete"},
]
# Transparent source-data and validation checks.
summary.append({"audit_type":"validation", "scenario":"county_point_check", "rule":"point covered by supplied GEOID 53033 polygon", "record_count":N, "candidate_facility_count":int(records.point_in_county.sum()), "location_group_count":np.nan, "records_with_known_beds":np.nan, "original_unknown_records":np.nan, "remaining_unknown_records":np.nan, "unknown_share":np.nan, "known_beds_sum":np.nan, "max_one_record_per_group_beds":np.nan, "note":f"{int((~records.point_in_county).sum())} points outside/boundary check; source attributes retained"})

# A tidy audit CSV holds scenario/validation metrics and close-pair review rows.
cols = sorted(set().union(*(r.keys() for r in summary + pair_rows)))
pd.DataFrame(summary + pair_rows).reindex(columns=cols).to_csv(AUDIT, index=False)
# Output one source-record feature per row, retaining all original input fields.
if GPKG.exists():
    GPKG.unlink()
records.to_file(GPKG, layer="open_records", driver="GPKG", index=False)
print(f"wrote {GPKG} ({N} records), {AUDIT}; ids={unique_ids}, exact_groups={exact_groups}, near100_groups={near_groups}, known_beds={reported_sum}, unknown={unknown}")
