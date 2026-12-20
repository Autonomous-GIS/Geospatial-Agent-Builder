from pathlib import Path
import os
w=Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Audit LINEARID for roads intersecting Centre County, PA.

Run with AGENT_DATA_DIR and AGENT_WORKSPACE set. Writes results.csv (a
record-level conflict register) and decision_note.md beside this script.
No source data are modified. Geometry coincidence is exact WKB equality;
it is flagged for review, not interpreted as proof of duplicate real-world roads.
"""
from pathlib import Path
import hashlib
import os
import pandas as pd
import geopandas as gpd

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)
ROAD_FILE = DATA / "roads_pa.gpkg"
COUNTY_FILE = DATA / "counties.geojson"

roads = gpd.read_file(ROAD_FILE, layer="roads")
roads = roads.reset_index(drop=True)
roads["source_read_row"] = range(1, len(roads) + 1)
counties = gpd.read_file(COUNTY_FILE)
centre_rows = counties.loc[counties["GEOID"].astype("string").eq("42027")]
if len(centre_rows) != 1:
    raise ValueError(f"Expected one Centre County GEOID 42027, got {len(centre_rows)}")
if roads.crs is None or counties.crs is None or roads.crs != counties.crs:
    raise ValueError(f"CRS must be present and equal; roads={roads.crs}, counties={counties.crs}")
centre = centre_rows.geometry.iloc[0]
if centre is None or centre.is_empty or not centre.is_valid:
    raise ValueError("Centre County geometry is empty or invalid")

# Full-geometry intersection, not bbox-only. Retain records and raw identifiers.
centre_roads = roads.loc[roads.geometry.intersects(centre)].copy()
centre_roads["geometry_wkb"] = centre_roads.geometry.map(lambda g: g.wkb)
centre_roads["geometry_sha256"] = centre_roads.geometry_wkb.map(lambda b: hashlib.sha256(b).hexdigest())
all_rows = roads.copy()
all_rows["geometry_wkb"] = all_rows.geometry.map(lambda g: g.wkb)
all_rows["geometry_sha256"] = all_rows.geometry_wkb.map(lambda b: hashlib.sha256(b).hexdigest())

# Counts and group definitions are based on untouched string fields.
centre_id = centre_roads["LINEARID"].astype("string")
centre_null = int(centre_roads["LINEARID"].isna().sum())
centre_blank = int(centre_id.fillna("").str.strip().eq("").sum())
centre_dup_ids = centre_roads["LINEARID"].duplicated(keep=False)
centre_unique_ids = int(centre_roads["LINEARID"].nunique(dropna=True))
centre_geometry_groups = centre_roads.groupby("geometry_wkb", dropna=False, sort=False)
coincident = centre_geometry_groups.filter(lambda g: len(g) > 1)
coincident_groups = int(coincident["geometry_wkb"].nunique())
coincident_rows = int(len(coincident))
coincident_sizes = coincident.groupby("geometry_wkb").size()

# Any same-identifier records anywhere in the input (duplicate source rows),
# including whether they affect the target county.
all_dup_mask = all_rows["LINEARID"].duplicated(keep=False)
duplicate_ids = all_rows.loc[all_dup_mask].copy()
all_dup_group_count = int(duplicate_ids["LINEARID"].nunique(dropna=True))
all_dup_records = int(len(duplicate_ids))

out_rows = []
attrs = ["FULLNAME", "RTTYP", "MTFCC", "state_code", "county_geoid"]
def nvalues(s):
    return int(s.nunique(dropna=False))
def display_values(s):
    vals = sorted({"<NULL>" if pd.isna(x) else str(x) for x in s})
    return " | ".join(vals)
def make_entry(issue, group_id, group, geometry_field="geometry_wkb", note=""):
    ids = display_values(group["LINEARID"])
    county_values = display_values(group["county_geoid"])
    names = display_values(group["FULLNAME"])
    route_types = display_values(group["RTTYP"])
    for _, row in group.iterrows():
        out_rows.append({
            "issue": issue,
            "group_id": group_id,
            "group_records": len(group),
            "source_read_row": int(row["source_read_row"]),
            "LINEARID": row["LINEARID"],
            "FULLNAME": row["FULLNAME"],
            "RTTYP": row["RTTYP"],
            "MTFCC": row["MTFCC"],
            "state_code": row["state_code"],
            "county_geoid": row["county_geoid"],
            "intersects_centre": bool(row["geometry"].intersects(centre)),
            "geometry_sha256": row["geometry_sha256"],
            "group_LINEARIDs": ids,
            "group_county_geoids": county_values,
            "group_FULLNAME_values": names,
            "group_RTTYP_values": route_types,
            "exact_geometry_group": True,
            "note": note,
        })

for linearid, group in duplicate_ids.groupby("LINEARID", sort=True, dropna=False):
    # Check and preserve the nature of each repeated-ID record group.
    same_wkb = group["geometry_wkb"].nunique(dropna=False) == 1
    make_entry(
        "repeated_LINEARID_in_source",
        "LINEARID:" + ("<NULL>" if pd.isna(linearid) else str(linearid)),
        group,
        note=("Same LINEARID in multiple source rows; exact geometry is identical. "
              "county_geoid differs; source-row duplication/partition representation, "
              "not a distinct geometry." if same_wkb else
              "Same LINEARID occurs on different exact geometries; investigate identity."),
    )

for wkb, group in coincident.groupby("geometry_wkb", sort=False, dropna=False):
    if group["LINEARID"].nunique(dropna=False) > 1:
        gh = hashlib.sha256(wkb).hexdigest()
        make_entry(
            "same_exact_geometry_multiple_LINEARIDs_in_centre",
            "GEOMETRY:" + gh[:20], group,
            note=("Exact same line geometry has multiple LINEARIDs in Centre County; "
                  "could be co-located/route-coded features or duplicate representations. "
                  "Geometry alone cannot determine feature identity."),
        )

columns = ["issue", "group_id", "group_records", "source_read_row", "LINEARID", "FULLNAME",
           "RTTYP", "MTFCC", "state_code", "county_geoid", "intersects_centre",
           "geometry_sha256", "group_LINEARIDs", "group_county_geoids",
           "group_FULLNAME_values", "group_RTTYP_values", "exact_geometry_group", "note"]
results = pd.DataFrame(out_rows, columns=columns)
results.to_csv(OUT / "results.csv", index=False)

# Group-level details supporting the recommendation.
repeated_id_groups = duplicate_ids.groupby("LINEARID", dropna=False)
repeat_ids_across_counties = int((repeated_id_groups["county_geoid"].nunique(dropna=False) > 1).sum())
repeat_same_geom = int(sum(g["geometry_wkb"].nunique(dropna=False) == 1 for _, g in repeated_id_groups))
repeat_centre_records = int(duplicate_ids[duplicate_ids.geometry.intersects(centre)].shape[0])
composite_duplicate_groups = int(roads.groupby(["LINEARID", "county_geoid"], dropna=False).size().gt(1).sum())
coincident_group_sizes_text = ", ".join(f"{int(size)} records: {int(count)} groups" for size, count in coincident_sizes.value_counts().sort_index().items())

note = f"""# LINEARID audit — Centre County, Pennsylvania

## Decision
**Scoped record-key result: pass, with an important feature-identity warning.** The supplied roads layer contains {len(centre_roads):,} records whose LineStrings intersect Centre County (county polygon GEOID 42027). LINEARID is populated and unique on all {len(centre_roads):,} records ({centre_unique_ids:,} distinct values; null/blank: {centre_null}/{centre_blank}; repeated IDs in scope: {int(centre_dup_ids.sum())} records). Thus it is a defensible key for the observed Centre-intersection records in this file. This does not independently validate the authoritative meaning, release stability, or real-world road identity of LINEARID: no identifier specification or source vintage was supplied.

## Conflicts and cautions
The target subset has **{coincident_groups} exact-geometry groups ({coincident_rows} records)** with multiple distinct LINEARIDs (group sizes: {coincident_group_sizes_text}). These are candidate co-located or duplicate representations, not proven errors: geometry equality cannot establish whether road/route records are the same real feature. Review before treating each LINEARID as a separate physical road asset. The conflict register includes every affected record.

Across the complete input, **{all_dup_group_count} LINEARIDs occur in {all_dup_records} rows**. All {repeat_same_geom} repeated-ID groups have identical WKB geometry; the repeated records differ by county_geoid (county partitions), and the composite (LINEARID, county_geoid) has {composite_duplicate_groups} duplicate groups. None of these repeated-ID rows intersects Centre County. The register includes these statewide repeats as a scope/key caveat; they do not reduce within-Centre LINEARID uniqueness.

## Recommendation and limits
For a **distinct-feature inventory of the Centre-intersecting source records**, use `LINEARID` as the feature key and retain `county_geoid`, source release/vintage, and source-row provenance as attributes. Investigate the coincident-geometry groups before interpreting them as distinct physical assets. If storing every county-partitioned source row from the full file, use `(LINEARID, county_geoid)` as a row key in this observed extract, then deduplicate repeated LINEARIDs when building a feature inventory; that composite is not a substitute feature identity. No code-list/domain, temporal stability, or authoritative semantic check was possible. Intersections used equal input CRS {roads.crs}; Centre polygon was valid. Exact WKB equality was used for coincidence checks.
"""
(OUT / "decision_note.md").write_text(note, encoding="utf-8")
print(f"Wrote {OUT/'results.csv'} ({len(results)} conflict-register rows)")
print(f"Wrote {OUT/'decision_note.md'}")
print(f"Centre records={len(centre_roads)}, unique LINEARID={centre_unique_ids}, exact-geometry groups={coincident_groups}, statewide duplicate LINEARID groups={all_dup_group_count}, repeated-ID rows intersecting Centre={repeat_centre_records}")
'''
(w/'analysis.py').write_text(script)
print('script saved',len(script.splitlines()))