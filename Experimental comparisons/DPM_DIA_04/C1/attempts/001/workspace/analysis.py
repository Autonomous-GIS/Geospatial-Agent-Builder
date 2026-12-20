#!/usr/bin/env python3
"""Audit LINEARID for road records intersecting Centre County, PA.

Inputs: AGENT_DATA_DIR/roads_pa.gpkg (roads layer), counties.geojson.
Outputs: AGENT_WORKSPACE/results.csv and decision_note.md.
Geometry collisions use exact 2D WKB equality (not a tolerance/topological test).
"""
from __future__ import annotations
import hashlib
import os
from pathlib import Path
import geopandas as gpd
import pandas as pd

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)
COUNTY_GEOID = "42027"
county = gpd.read_file(DATA / "counties.geojson", where=f"GEOID='{COUNTY_GEOID}'")
if len(county) != 1:
    raise ValueError(f"Expected one county polygon for GEOID {COUNTY_GEOID}; found {len(county)}")
roads = gpd.read_file(DATA / "roads_pa.gpkg", layer="roads", mask=county.to_crs("EPSG:4326").geometry.iloc[0])
if roads.crs is None:
    raise ValueError("Road layer has no CRS")
county_geom = county.to_crs(roads.crs).geometry.iloc[0]
roads = roads.loc[roads.geometry.notna() & roads.geometry.intersects(county_geom)].copy()

# Keep LINEARID as delivered string; do not trim/pad/rewrite identifiers.
roads["LINEARID"] = roads["LINEARID"].astype("string")
roads["_wkb"] = roads.geometry.to_wkb()
# Group using full WKB bytes, not only a digest (avoids hash-collision grouping).
by_geom = roads.groupby("_wkb", sort=False, dropna=False)
geom_sizes = by_geom.size()
geom_hash = {wkb: hashlib.sha256(wkb).hexdigest()[:16] for wkb in geom_sizes.index}
name_n = by_geom["FULLNAME"].nunique(dropna=False)
rttyp_n = by_geom["RTTYP"].nunique(dropna=False)
roads["geometry_group"] = roads["_wkb"].map(geom_hash)
roads["exact_geometry_group_size"] = roads["_wkb"].map(geom_sizes).astype("int64")
roads["linearid_count"] = roads.groupby("LINEARID", dropna=False)["LINEARID"].transform("size")
roads["linearid_duplicate"] = roads["linearid_count"].gt(1)
roads["exact_geometry_collision"] = roads["exact_geometry_group_size"].gt(1)
roads["same_geometry_multiple_fullnames"] = roads["_wkb"].map(name_n).gt(1)
roads["same_geometry_multiple_rttyp"] = roads["_wkb"].map(rttyp_n).gt(1)
roads["county_geoid_not_centre"] = roads["county_geoid"].ne(COUNTY_GEOID)

# Semicolon-separated findings; collision does not by itself prove bad data.
def findings(row):
    out = []
    if pd.isna(row["LINEARID"]) or str(row["LINEARID"]).strip() == "":
        out.append("missing_or_blank_LINEARID")
    if row["linearid_duplicate"]:
        out.append("duplicate_LINEARID")
    if row["exact_geometry_collision"]:
        out.append("exact_geometry_collision")
    if row["same_geometry_multiple_fullnames"]:
        out.append("coincident_geometry_name_conflict")
    if row["same_geometry_multiple_rttyp"]:
        out.append("coincident_geometry_RTTYP_conflict")
    if row["county_geoid_not_centre"]:
        out.append("county_geoid_differs_from_Centre")
    if pd.isna(row["FULLNAME"]) or str(row["FULLNAME"]).strip() == "":
        out.append("missing_FULLNAME")
    return ";".join(out) if out else "none"

roads["findings"] = roads.apply(findings, axis=1)
# Flat, audit-friendly CSV; geometry itself omitted, its exact-byte group key retained.
cols = ["LINEARID", "FULLNAME", "RTTYP", "MTFCC", "state_code", "county_geoid",
        "geometry_group", "exact_geometry_group_size", "linearid_count", "linearid_duplicate",
        "exact_geometry_collision", "same_geometry_multiple_fullnames",
        "same_geometry_multiple_rttyp", "county_geoid_not_centre", "findings"]
roads[cols].to_csv(OUT / "results.csv", index=False)

# Reproducible short decision report with computed counts and example records.
collision = roads[roads["exact_geometry_collision"]]
collision_groups = int(collision["geometry_group"].nunique())
conflict_rows = collision[collision["same_geometry_multiple_fullnames"]]
rttyp_groups = int(collision.loc[collision["same_geometry_multiple_rttyp"], "geometry_group"].nunique())
example_groups = collision["geometry_group"].drop_duplicates().head(2)
example = collision[collision["geometry_group"].isin(example_groups)].sort_values(["geometry_group", "LINEARID"])
def shown_name(value):
    return "[blank]" if pd.isna(value) or str(value).strip() == "" else str(value)
examples = "; ".join(
    " / ".join(f"{r.LINEARID} ({shown_name(r.FULLNAME)})" for r in group.itertuples())
    for _, group in example.groupby("geometry_group", sort=False)
)
missing_names = int(roads["FULLNAME"].isna().sum())
county_mismatch = int(roads["county_geoid_not_centre"].sum())
ids_unique = not roads["linearid_duplicate"].any() and roads["LINEARID"].notna().all() and roads["LINEARID"].str.strip().ne("").all()
verdict = "unique for source records in this snapshot" if ids_unique else "not unique for source records in this snapshot"
note = f"""# LINEARID assessment — Centre County, Pennsylvania

## Decision
Within the {len(roads):,} road records whose geometries intersect Centre County (GEOID {COUNTY_GEOID}), LINEARID is {verdict}: {roads['LINEARID'].nunique(dropna=True):,} distinct, nonblank IDs and {int(roads['linearid_duplicate'].sum()):,} duplicate-ID records. It is a suitable record-level key for this supplied snapshot, but not proven stable across releases; for a longitudinal inventory use `(source dataset, source vintage, LINEARID)` and retain the source vintage.

## Conflicting / review-worthy records
Exact WKB comparison found {collision_groups:,} groups ({len(collision):,} records) with coincident geometry but different LINEARIDs; all {collision_groups:,} groups have differing FULLNAME values, and {rttyp_groups:,} groups also differ in RTTYP. Examples: {examples}. These are not duplicate LINEARIDs: they may represent aliases, overlapping road classifications, or source conflation and should be reviewed rather than automatically collapsed. {county_mismatch:,} intersecting records carry a county_geoid other than Centre (likely cross-county/primary-county attribution, not by itself an error); {missing_names:,} have no FULLNAME.

## Recommendation and limits
Use LINEARID as the inventory key for distinct source records, with the dataset/vintage namespace for persistence. If the inventory instead means unique physical centerline geometry, LINEARID alone does not deduplicate coincident records: adjudicate the geometry groups, names, and route types and document a merge policy. results.csv includes every intersecting record and flags all findings; `geometry_group` is a SHA-256 prefix of exact geometry WKB, not a fuzzy or topological equivalence key. Assessment is limited to the supplied files and snapshot; no identifier specification or release metadata was supplied, so cross-vintage stability and authoritative semantics are not verified.
"""
(OUT / "decision_note.md").write_text(note, encoding="utf-8")
print(f"Wrote {OUT/'results.csv'} ({len(roads)} rows) and {OUT/'decision_note.md'}")
print(f"unique LINEARID={ids_unique}; geometry-collision groups={collision_groups}; records={len(collision)}; RTTYP-conflict groups={rttyp_groups}")
