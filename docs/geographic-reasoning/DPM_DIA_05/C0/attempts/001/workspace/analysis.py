#!/usr/bin/env python3
"""Rebuild the King County clipped road inventory and its audit summary.

Inputs are read-only: roads_wa.gpkg (statewide road lines) and counties.geojson.
Lengths are measured in EPSG:32610 (UTM zone 10N), and output linework is
clipped to GEOID 53033's supplied county polygon. Clipping is geometric only;
no network topology or traversability is inferred.
"""
from pathlib import Path
import os, hashlib
import numpy as np
import pandas as pd
import geopandas as gpd
import shapely
from shapely.geometry import LineString, MultiLineString, GeometryCollection

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)
ROADS = DATA / "roads_wa.gpkg"
COUNTIES = DATA / "counties.geojson"
GEOID = "53033"
METRIC_CRS = "EPSG:32610"  # UTM 10N, appropriate for King County

def add(rows, metric, value, unit="", method="", note=""):
    rows.append(dict(metric=metric, value=value, unit=unit, method=method, note=note))

def line_parts(g):
    """Recursively return only line components of an intersection."""
    if g is None or g.is_empty:
        return []
    if g.geom_type == "LineString":
        return [g]
    if g.geom_type in ("MultiLineString", "GeometryCollection"):
        out = []
        for part in g.geoms:
            out.extend(line_parts(part))
        return out
    return []

def make_line_geometry(g):
    parts = line_parts(g)
    if not parts:
        return None
    if len(parts) == 1:
        return parts[0]
    return MultiLineString(parts)

def norm_hash(g):
    # normalize makes exact duplicate detection insensitive to line direction.
    return hashlib.sha256(g.normalize().wkb).hexdigest()

roads = gpd.read_file(ROADS, layer="roads")
if roads.crs is None:
    raise ValueError("Road input has no CRS")
counties = gpd.read_file(COUNTIES)
king_rows = counties[counties["GEOID"].astype(str) == GEOID]
if len(king_rows) != 1:
    raise ValueError(f"Expected one King County polygon for GEOID {GEOID}; found {len(king_rows)}")
boundary_ll = king_rows.to_crs(roads.crs).geometry.iloc[0]
boundary_m = gpd.GeoSeries([boundary_ll], crs=roads.crs).to_crs(METRIC_CRS).iloc[0]

# Source-record ordinal is stable for the input layer's read order and allows
# every output row to be traced to one feature even if IDs/attributes repeat.
roads = roads.reset_index(drop=True)
roads["source_row"] = np.arange(len(roads), dtype=np.int64)
# Spatially select all records intersecting the county polygon, regardless of
# county_geoid. This is deliberate: the supplied county attribution disagrees
# with the supplied polygon at the boundary.
# Query after projection so the spatial selection and clipping use the same
# planar geometry; querying longitude/latitude can miss boundary-edge records
# because projected straight segments and geographic chords differ slightly.
roads_m = roads.to_crs(METRIC_CRS)
try:
    candidate_ix = roads_m.sindex.query(boundary_m, predicate="intersects")
except Exception:
    candidate_ix = roads_m.sindex.query(boundary_m)
candidates = roads.iloc[np.asarray(candidate_ix, dtype=int)].copy().reset_index(drop=True)
geom_by_row = dict(zip(roads_m.source_row.astype(int), roads_m.geometry))

# All records coded to King County are separately evaluated for spatial/code
# disagreement, whether or not they intersect the supplied county polygon.
king_coded = roads[roads["county_geoid"].astype(str) == GEOID].copy()

# Project source candidates to calculate original and clipped lengths and flags.
source_hashes = {int(r.source_row): norm_hash(geom_by_row[int(r.source_row)])
                 for _, r in candidates.iterrows()}
source_hash_counts = pd.Series(source_hashes).value_counts()
clipped_rows = []
for _, r in candidates.iterrows():
    src = geom_by_row[int(r.source_row)]
    source_len = float(src.length)
    inter = src.intersection(boundary_m)
    clip_geom = make_line_geometry(inter)
    clip_len = 0.0 if clip_geom is None else float(clip_geom.length)
    outside_len = max(0.0, source_len - clip_len)
    if clip_len <= 0.001:  # discard point-only touches / sub-mm remnants
        continue
    status = "crosses_boundary" if outside_len > 0.01 else "inside_boundary"
    out = {k: r[k] for k in roads.columns if k != "geometry"}
    out["source_length_m"] = source_len
    out["clip_length_m"] = clip_len
    out["inside_fraction"] = min(1.0, clip_len / source_len) if source_len else np.nan
    out["boundary_status"] = status
    out["county_match"] = str(r.get("county_geoid", "")) == GEOID
    source_hash = source_hashes[int(r.source_row)]
    out["source_dup_group"] = source_hash
    out["source_dup_n"] = int(source_hash_counts[source_hash])
    out["source_exact_dup"] = int(source_hash_counts[source_hash]) > 1
    out["geometry"] = clip_geom
    clipped_rows.append(out)

if not clipped_rows:
    raise ValueError("No line length remained inside county polygon")
clipped = gpd.GeoDataFrame(clipped_rows, geometry="geometry", crs=METRIC_CRS)
# Exact coincident clipped geometry groups are flagged, never auto-deleted.
clipped["dup_group"] = clipped.geometry.map(norm_hash)
group_n = clipped.groupby("dup_group").size()
clipped["dup_n"] = clipped["dup_group"].map(group_n).astype("int32")
clipped["exact_clip_dup"] = clipped["dup_n"] > 1

# Transfer attributes to WGS84 for interoperable storage; metric length fields
# remain explicit and are not recomputed from angular coordinates.
output = clipped.to_crs("EPSG:4326")
output = output[[
    "source_row", "LINEARID", "FULLNAME", "RTTYP", "MTFCC", "state_code",
    "county_geoid", "county_match", "source_length_m", "clip_length_m",
    "inside_fraction", "boundary_status", "source_dup_group",
    "source_dup_n", "source_exact_dup", "dup_group", "dup_n",
    "exact_clip_dup", "geometry"
]]
output.to_file(OUT / "roads_reviewed.gpkg", layer="roads_reviewed", driver="GPKG", index=False)

# Audit is a compact, reproducible metric ledger. Per-feature provenance and
# review flags are in roads_reviewed.gpkg.
audit = []
add(audit, "input_records", len(roads), "features", "all records in roads layer")
add(audit, "input_crs", roads.crs.to_string(), "", "source layer CRS")
add(audit, "king_polygon_geoid", GEOID, "", "counties.geojson GEOID")
add(audit, "king_coded_source_records", len(king_coded), "features", "county_geoid == 53033")
add(audit, "king_coded_unique_LINEARID", int(king_coded.LINEARID.nunique()), "IDs", "non-null distinct values")
add(audit, "king_coded_repeated_LINEARID_records", int(king_coded.LINEARID.duplicated(keep=False).sum()), "features", "all occurrences of repeated LINEARID")
king_source_hash = king_coded.geometry.map(norm_hash)
king_source_counts = king_source_hash.value_counts()
add(audit, "king_coded_exact_geometry_duplicate_groups", int((king_source_counts > 1).sum()), "groups", "normalized source geometry equality, direction-insensitive")
add(audit, "king_coded_exact_geometry_duplicate_records", int(king_source_counts[king_source_counts > 1].sum()), "features", "all members of exact source geometry duplicate groups")
add(audit, "king_coded_valid_geometries", int(king_coded.geometry.is_valid.sum()), "features", "Shapely 2D validity check")
add(audit, "king_coded_empty_geometries", int(king_coded.geometry.is_empty.sum()), "features", "empty source geometries")

# Lengths and boundary behavior for King-coded source records.
king_m = gpd.GeoDataFrame(king_coded, geometry="geometry", crs=roads.crs).to_crs(METRIC_CRS)
king_src_len = king_m.geometry.length.to_numpy()
king_clip_len = np.array([g.intersection(boundary_m).length for g in king_m.geometry], dtype=float)
king_out_len = np.maximum(king_src_len - king_clip_len, 0)
king_intersects = king_m.geometry.intersects(boundary_m).to_numpy()
add(audit, "king_coded_unclipped_length", float(king_src_len.sum()/1000), "km", "sum of source line lengths in EPSG:32610")
add(audit, "king_coded_length_inside_polygon", float(king_clip_len.sum()/1000), "km", "sum of line/polygon intersection lengths")
add(audit, "king_coded_records_no_line_inside", int((king_clip_len <= .001).sum()), "features", "intersection line length <= 1 mm")
add(audit, "king_coded_records_crossing_or_outside", int((king_out_len > .01).sum()), "features", "source length minus in-polygon length > 1 cm")
add(audit, "king_coded_partial_boundary_crossings", int(((king_clip_len > .001) & (king_out_len > .01)).sum()), "features", "positive line length inside and >1 cm outside")
add(audit, "king_coded_boundary_intersections", int(king_intersects.sum()), "features", "source geometry intersects polygon; includes touches")
add(audit, "king_coded_outside_length", float(king_out_len.sum()/1000), "km", "source minus clipped lengths, subject to projection/overlay precision")

# County-code attribution for line features spatially intersecting King County.
add(audit, "polygon_candidate_records", len(candidates), "features", "source line geometry intersects supplied King polygon")
add(audit, "polygon_candidates_exact_source_geometry_duplicate_groups", int((source_hash_counts > 1).sum()), "groups", "normalized projected source geometry equality, direction-insensitive")
add(audit, "polygon_candidates_exact_source_geometry_duplicate_records", int(source_hash_counts[source_hash_counts > 1].sum()), "features", "all candidate members of exact source geometry duplicate groups")
add(audit, "clipped_inventory_records", len(output), "features", "positive clipped line length > 1 mm")
add(audit, "point_only_or_submillimeter_candidates", int(len(candidates)-len(clipped)), "features", "candidate rows excluded from line inventory")
add(audit, "nonKing_attributed_clipped_records", int((~clipped.county_match).sum()), "features", "county_geoid != 53033; retained and flagged, not silently dropped")
add(audit, "nonKing_attributed_clipped_length", float(clipped.loc[~clipped.county_match, "clip_length_m"].sum()/1000), "km", "in-polygon line length with other county_geoid")
add(audit, "clipped_inventory_gross_length", float(clipped.clip_length_m.sum()/1000), "km", "all clipped records, including exact coincident geometries")
add(audit, "clipped_inventory_unique_exact_geometry_length", float(clipped.groupby("dup_group").clip_length_m.first().sum()/1000), "km", "one length per exact normalized clipped geometry; sensitivity only")
add(audit, "exact_duplicate_clipped_groups", int((group_n > 1).sum()), "groups", "normalized 2D geometry equality, direction-insensitive")
add(audit, "records_in_exact_duplicate_clipped_groups", int(group_n[group_n > 1].sum()), "features", "all members of duplicate groups")
add(audit, "exact_duplicate_extra_length", float((clipped.groupby("dup_group").clip_length_m.first() * (group_n-1)).sum()/1000), "km", "gross minus one-per-exact-geometry sensitivity; no automatic deletion")

# Feature-length distribution of the clipped inventory.
vals = clipped.clip_length_m.to_numpy()/1000
for q, name in [(0, "min"), (.5, "median"), (.9, "p90"), (.95, "p95"), (.99, "p99"), (1, "max")]:
    add(audit, f"clipped_feature_length_{name}", float(np.quantile(vals, q)), "km", "per source record after polygon clipping")
add(audit, "clipped_feature_length_mean", float(vals.mean()), "km", "per source record after polygon clipping")
add(audit, "source_linestrings_with_multiple_vertices_king_code", int((king_coded.geometry.map(lambda g: len(g.coords) > 2)).sum()), "features", "source King-coded LineStrings; vertex count is not topological segmentation")

# Exact endpoint-coordinate incidences in King-coded source geometries. These
# are diagnostic only: coordinate equality does not establish a traversable link.
from collections import Counter
endpoint_counts = Counter()
for g in king_coded.geometry:
    cs = list(g.coords)
    endpoint_counts[tuple(cs[0][:2])] += 1
    endpoint_counts[tuple(cs[-1][:2])] += 1
freq = np.asarray(list(endpoint_counts.values()), dtype=int)
add(audit, "king_coded_unique_exact_endpoint_coordinates", int(len(freq)), "coordinates", "2D exact coordinate keys, before clipping")
add(audit, "king_coded_endpoint_incidences_degree_1", int((freq == 1).sum()), "endpoint incidences", "coordinate occurs once; diagnostic only")
add(audit, "king_coded_endpoint_coordinates_degree_2plus", int((freq >= 2).sum()), "coordinates", "coordinate occurs at least twice; not a network node assertion")
add(audit, "king_coded_endpoint_coordinates_degree_3plus", int((freq >= 3).sum()), "coordinates", "coordinate occurs at least three times; duplicates can inflate counts")

# Additional records per source county code represented in the clipped output.
for code, grp in clipped.groupby("county_geoid", dropna=False):
    add(audit, f"clipped_records_county_geoid_{code}", len(grp), "features", "source attribution among clipped records")
    add(audit, f"clipped_length_county_geoid_{code}", float(grp.clip_length_m.sum()/1000), "km", "in-polygon clipped length by source attribution")

pd.DataFrame(audit).to_csv(OUT / "audit.csv", index=False)

# concise execution checks
print(f"Wrote {len(output):,} clipped features; gross line length {clipped.clip_length_m.sum()/1000:,.3f} km")
print(f"Exact coincident groups: {(group_n > 1).sum():,}; outputs: {OUT}")
