from pathlib import Path
import os
script=r'''#!/usr/bin/env python3
"""Audit LINEARID for road records intersecting Centre County, Pennsylvania.

Reads roads_pa.gpkg and counties.geojson from AGENT_DATA_DIR (read-only),
then writes results.csv to AGENT_WORKSPACE. Selection is a geometric
intersection in EPSG:4326, not a county_geoid attribute filter.
"""
import os
import json
import sqlite3
import hashlib
from pathlib import Path

import geopandas as gpd
import pandas as pd
from shapely.geometry import shape

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
roads_path = DATA / "roads_pa.gpkg"
counties_path = DATA / "counties.geojson"

with counties_path.open(encoding="utf-8") as f:
    counties = json.load(f)
county_feature = next(
    feat for feat in counties["features"]
    if str(feat["properties"].get("GEOID")) == "42027"
)
county_geom = shape(county_feature["geometry"])

# Read only features in the county's bounding box, then apply the exact polygon.
# Both supplied datasets are in geographic coordinates (EPSG:4326).
bbox_rows = gpd.read_file(roads_path, layer="roads", bbox=county_geom.bounds)
selected = bbox_rows.loc[bbox_rows.geometry.intersects(county_geom)].copy()
if selected.empty:
    raise RuntimeError("No road features intersect Centre County")

# LINEARID and exact stored-geometry group statistics within the extract.
selected["linearid_count_in_intersection"] = (
    selected.groupby("LINEARID")["LINEARID"].transform("size").astype(int)
)
geom_hashes = selected.geometry.map(
    lambda geom: hashlib.sha256(geom.wkb).hexdigest()
)
geom_sizes = geom_hashes.value_counts()
selected["exact_geometry_group_size"] = geom_hashes.map(geom_sizes).astype(int)
selected["exact_geometry_group"] = geom_hashes.where(
    selected["exact_geometry_group_size"] > 1, ""
)
selected["LINEARID_conflict_in_intersection"] = (
    selected["linearid_count_in_intersection"] > 1
)

# Read source GeoPackage primary keys and source-wide LINEARID frequencies for
# the selected IDs. Batched parameters keep SQLite variable counts modest.
ids = selected["LINEARID"].dropna().astype(str).unique().tolist()
con = sqlite3.connect(f"file:{roads_path}?mode=ro", uri=True)
source_rows = []
source_counts = {}
for start in range(0, len(ids), 500):
    batch = ids[start:start + 500]
    marks = ",".join("?" for _ in batch)
    source_rows.extend(con.execute(
        f"SELECT fid, LINEARID FROM roads WHERE LINEARID IN ({marks})", batch
    ).fetchall())
    source_counts.update(con.execute(
        f"SELECT LINEARID, COUNT(*) FROM roads WHERE LINEARID IN ({marks}) "
        "GROUP BY LINEARID", batch
    ).fetchall())
con.close()
source_fids = {}
for fid, linearid in source_rows:
    source_fids.setdefault(str(linearid), []).append(int(fid))
selected["source_fid"] = selected["LINEARID"].astype(str).map(
    lambda lid: ";".join(map(str, sorted(source_fids.get(lid, []))))
)
selected["linearid_count_in_source"] = selected["LINEARID"].astype(str).map(
    source_counts
).astype(int)

# This should be unique for this county subset; fail loudly if future inputs differ.
if selected["LINEARID"].isna().any() or selected["LINEARID"].duplicated().any():
    raise RuntimeError("LINEARID is null or repeated in Centre intersection")
if selected["source_fid"].str.contains(";").any():
    raise RuntimeError("A selected LINEARID has multiple source rows")

cols = [
    "source_fid", "LINEARID", "FULLNAME", "RTTYP", "MTFCC",
    "state_code", "county_geoid", "linearid_count_in_intersection",
    "linearid_count_in_source", "LINEARID_conflict_in_intersection",
    "exact_geometry_group", "exact_geometry_group_size",
]
result = selected[cols].sort_values("LINEARID", kind="stable")
result.to_csv(OUT / "results.csv", index=False)

# Dataset-wide collision audit (counts only; these are outside this extract).
con = sqlite3.connect(f"file:{roads_path}?mode=ro", uri=True)
global_stats = con.execute("""
    SELECT COUNT(*), COUNT(DISTINCT LINEARID),
           SUM(CASE WHEN LINEARID IS NULL OR LINEARID='' THEN 1 ELSE 0 END)
    FROM roads
""").fetchone()
dup_groups, dup_rows = con.execute("""
    SELECT COUNT(*), SUM(n) FROM (
        SELECT LINEARID, COUNT(*) AS n FROM roads
        GROUP BY LINEARID HAVING COUNT(*) > 1
    )
""").fetchone()
dup_sizes = con.execute("""
    SELECT n, COUNT(*) FROM (
        SELECT LINEARID, COUNT(*) AS n FROM roads
        GROUP BY LINEARID HAVING COUNT(*) > 1
    ) GROUP BY n
""").fetchall()
con.close()

geom_groups = selected.loc[selected["exact_geometry_group_size"] > 1]
geom_summary = geom_groups.groupby("exact_geometry_group").agg(
    n=("LINEARID", "size"), ids=("LINEARID", "nunique")
)
print(f"Centre-intersecting rows: {len(selected)}")
print(f"Unique/non-null LINEARID: {selected.LINEARID.nunique()}/{selected.LINEARID.notna().sum()}")
print(f"Intersecting rows tagged to another county_geoid: {(selected.county_geoid != '42027').sum()}")
print(f"Exact-WKB duplicate groups/records: {len(geom_summary)}/{len(geom_groups)}")
print(f"Exact-geometry groups with distinct LINEARIDs: {(geom_summary.ids > 1).sum()}")
print(f"Source rows/distinct IDs/null-or-blank IDs: {global_stats}")
print(f"Source repeated-ID groups/rows and group-size distribution: {dup_groups}/{dup_rows}, {dup_sizes}")
print(f"Wrote {OUT / 'results.csv'} ({len(result)} records)")
'''
Path(os.environ['AGENT_WORKSPACE'],'analysis.py').write_text(script)
print('written',len(script))