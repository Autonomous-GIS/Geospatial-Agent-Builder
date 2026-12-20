from pathlib import Path
import os
ws=Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Create a conservative, auditable King County roads review.
Inputs are read-only; outputs are written to AGENT_WORKSPACE (or this script's directory).
No geometry is repaired, clipped, deduplicated, snapped, or converted into routing links.
"""
import os, json
from pathlib import Path
from collections import Counter
import numpy as np
import pandas as pd
import geopandas as gpd
import shapely

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ.get("AGENT_WORKSPACE", Path(__file__).resolve().parent))
OUT.mkdir(parents=True, exist_ok=True)
ROAD_FILE = DATA / "roads_wa.gpkg"
COUNTY_FILE = DATA / "counties.geojson"
COUNTY = "53033"
METRIC_CRS = "EPSG:32610"  # King County lies in UTM zone 10N.
TOL_M = 1.0               # screening tolerance, not a snapping instruction

source = gpd.read_file(ROAD_FILE, layer="roads", where=f"county_geoid = '{COUNTY}'")
if source.crs is None:
    raise ValueError("Road source has no CRS")
if not (source.county_geoid == COUNTY).all():
    raise AssertionError("County filter failed")
county_rows = gpd.read_file(COUNTY_FILE)
selected = county_rows.loc[county_rows.GEOID == COUNTY]
if len(selected) != 1:
    raise ValueError("Expected exactly one King County polygon")
poly = selected.to_crs(METRIC_CRS).geometry.iloc[0]
metric = source.to_crs(METRIC_CRS)
geoms = np.asarray(metric.geometry.values, dtype=object)

# Base geometry and boundary measurements (all lengths are planar meters).
valid = np.asarray(shapely.is_valid(geoms), dtype=bool)
empty = np.asarray(shapely.is_empty(geoms), dtype=bool)
line_m = np.asarray(shapely.length(geoms), dtype=float)
inside_geom = np.asarray(shapely.intersection(geoms, poly), dtype=object)
outside_geom = np.asarray(shapely.difference(geoms, poly), dtype=object)
inside_m = np.asarray(shapely.length(inside_geom), dtype=float)
outside_m = np.asarray(shapely.length(outside_geom), dtype=float)
boundary_contact = np.asarray(shapely.intersects(geoms, poly.boundary), dtype=bool)
within_poly = np.asarray(shapely.covered_by(geoms, poly), dtype=bool)

# Group geometrically equal lines independent of vertex order/direction, preserving rows.
normalized = [shapely.to_wkb(shapely.normalize(g)) if g is not None else None for g in geoms]
geom_counts = Counter(normalized)
repeat_n = np.asarray([geom_counts[k] if k is not None else 0 for k in normalized], dtype=np.int32)

# Terminal proximity screening: a terminal has a peer if another feature's endpoint
# is within 1 m. This is not topology validation and does not establish a connection.
starts = shapely.get_point(geoms, 0)
ends = shapely.get_point(geoms, -1)
endpoints = np.concatenate([starts, ends])
endpoint_owner = np.concatenate([np.arange(len(geoms)), np.arange(len(geoms))])
tree = shapely.STRtree(endpoints)
pairs = tree.query(endpoints, predicate="dwithin", distance=TOL_M)
peer_counts = np.zeros(len(endpoints), dtype=np.int32)
mask = endpoint_owner[pairs[0]] != endpoint_owner[pairs[1]]
np.add.at(peer_counts, pairs[0][mask], 1)
peer_by_line = peer_counts[:len(geoms)] + peer_counts[len(geoms):]
unmatched_by_line = (peer_counts[:len(geoms)] == 0).astype(np.int8) + (peer_counts[len(geoms):] == 0).astype(np.int8)

# Retain original WGS84 geometries and attributes; append explicit measures/flags.
reviewed = source.copy()
reviewed["length_m"] = line_m
reviewed["inside_kc_m"] = inside_m
reviewed["outside_kc_m"] = outside_m
reviewed["geom_valid"] = valid
reviewed["geom_empty"] = empty
reviewed["zero_length"] = line_m <= 0
reviewed["repeat_geom_n"] = repeat_n
reviewed["repeat_geom"] = repeat_n > 1
reviewed["kc_boundary_contact"] = boundary_contact
reviewed["kc_within"] = within_poly
reviewed["kc_outside_gt_1cm"] = outside_m > 0.01
reviewed["endpoint_peer_1m_n"] = peer_by_line
reviewed["endpoint_unmatched_1m_n"] = unmatched_by_line

# Row-level audit is intentionally keyed by the retained source LINEARID.
audit_cols = ["LINEARID", "FULLNAME", "RTTYP", "MTFCC", "state_code", "county_geoid",
              "length_m", "inside_kc_m", "outside_kc_m", "geom_valid", "geom_empty",
              "zero_length", "repeat_geom_n", "repeat_geom", "kc_boundary_contact",
              "kc_within", "kc_outside_gt_1cm", "endpoint_peer_1m_n",
              "endpoint_unmatched_1m_n"]
reviewed[audit_cols].to_csv(OUT / "audit.csv", index=False)
reviewed.to_file(OUT / "roads_reviewed.gpkg", layer="roads_reviewed", driver="GPKG", index=False)

# Boundary attribution diagnostic: other county-coded rows whose geometries enter King.
# Report as candidate source length only; do not add it to the reviewed population.
allroads = gpd.read_file(ROAD_FILE, layer="roads").to_crs(METRIC_CRS)
near_idx = allroads.sindex.query(poly, predicate="intersects")
other = allroads.iloc[near_idx]
other = other.loc[other.county_geoid != COUNTY]
other_inside = np.asarray(shapely.intersection(np.asarray(other.geometry.values, dtype=object), poly), dtype=object)
other_inside_m = np.asarray(shapely.length(other_inside), dtype=float)
other_positive = other_inside_m > 0.01
other_count = int(other_positive.sum())
other_m = float(other_inside_m[other_positive].sum())

# Independently computed QA summary.
ids_unique = int(source.LINEARID.nunique(dropna=False))
summary = {
    "feature_count": int(len(source)), "unique_LINEARID": ids_unique,
    "invalid_or_empty": int((~valid | empty).sum()), "zero_length": int((line_m <= 0).sum()),
    "length_total_m": float(line_m.sum()), "length_inside_kc_m": float(inside_m.sum()),
    "length_outside_kc_m": float(outside_m.sum()),
    "outside_gt_1cm_rows": int((outside_m > 0.01).sum()),
    "boundary_contact_rows": int(boundary_contact.sum()),
    "not_intersecting_county_rows": int((~np.asarray(shapely.intersects(geoms, poly), dtype=bool)).sum()),
    "repeat_geometry_groups": int(sum(v > 1 for v in geom_counts.values())),
    "rows_in_repeat_geometry_groups": int(sum(v for v in geom_counts.values() if v > 1)),
    "extra_repeat_geometry_rows": int(sum(v - 1 for v in geom_counts.values() if v > 1)),
    "shorter_than_15m_rows": int((line_m < 15).sum()),
    "length_quantiles_m_0_01_50_99": [float(x) for x in np.quantile(line_m, [0.01, 0.5, 0.99])],
    "endpoint_count": int(len(endpoints)),
    "endpoint_with_peer_within_1m": int((peer_counts > 0).sum()),
    "endpoint_without_peer_within_1m": int((peer_counts == 0).sum()),
    "other_county_rows_intersecting_inside_gt_1cm": other_count,
    "other_county_assigned_inside_length_m_sum": other_m,
    "metric_crs": METRIC_CRS, "endpoint_tolerance_m": TOL_M
}
(OUT / "analysis_summary.json").write_text(json.dumps(summary, indent=2))

# Concise decision note; source date/lineage not present in supplied inputs.
km_total = summary["length_total_m"] / 1000
km_inside = summary["length_inside_kc_m"] / 1000
km_outside = summary["length_outside_kc_m"] / 1000
km_other = other_m / 1000
note = f"""# King County road extract review

## Decision
Usable **with qualifications** for feature-level mapped-length inventory; not validated as a complete, clean county network and not suitable by itself for defensible routing/connectivity counts. Original records and geometries are retained. No duplicates were removed, no lines snapped or clipped, and no junction links inferred.

## Evidence
The county-code selection contains {len(source):,} LineString records and {ids_unique:,} distinct LINEARID values. All geometries are valid/non-empty and nonzero length. In EPSG:32610, source feature length sums to {km_total:,.1f} km; intersecting those lines with the supplied King County polygon yields {km_inside:,.1f} km inside and {km_outside:,.1f} km outside. {int((outside_m > 0.01).sum()):,} rows have >1 cm outside; {int(boundary_contact.sum()):,} contact the county boundary and {summary['not_intersecting_county_rows']:,} do not intersect the polygon. Thus county-code selection is not equivalent to spatial clipping.

There are {summary['repeat_geometry_groups']:,} orientation-normalized repeated-geometry groups ({summary['rows_in_repeat_geometry_groups']:,} rows; {summary['extra_repeat_geometry_rows']:,} extra occurrences), despite unique LINEARID values; records are retained and flagged. Segment lengths range from {line_m.min():.1f} m to {line_m.max()/1000:.1f} km (median {np.median(line_m):.1f} m); short pieces merit review but are not automatically errors. A 1 m endpoint screen finds {summary['endpoint_with_peer_within_1m']:,}/{len(endpoints):,} endpoints with another feature endpoint nearby; this is only a fragmentation/inspection cue, not a graph. Grade separation, access, and endpoint-to-interior junctions are unresolved.

A spatial check finds {other_count:,} other-county-coded records with >1 cm of geometry inside King (sum {km_other:.1f} km). These are candidate boundary omissions, not added to the inventory or treated as unique length; overlap/repeat status is unresolved. Source date/lineage are absent.

## Use
Use `inside_kc_m` for a boundary-limited mapped-length total, with source population and completeness caveats. Use `length_m` for retained whole-feature totals. For connectivity claims, require authoritative level/access attributes and validated topology; inspect flagged repeats, boundary cases, and endpoint candidates first. `audit.csv` is row-level; `analysis.py` reproduces outputs.
"""
(OUT / "decision_note.md").write_text(note)
print(json.dumps(summary, indent=2))
print("Wrote", OUT)
'''
(ws/'analysis.py').write_text(script)
print('wrote',ws/'analysis.py',len(script))