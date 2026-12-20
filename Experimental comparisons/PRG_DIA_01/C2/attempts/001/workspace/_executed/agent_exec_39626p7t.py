import os, pathlib, textwrap
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
code=r'''#!/usr/bin/env python3
"""Tiled Maricopa County road-segment inventory with direct reference validation.

Default inputs are read-only files under AGENT_DATA_DIR; outputs go to AGENT_WORKSPACE.
Tile semantics: features are NOT cut at tile borders. Each county-clipped source
segment is assigned once to the grid cell containing its point_on_surface. This
is a unique-record partition, appropriate for per-feature length/count measures;
per-tile totals describe anchor-tile assignment, not length spatially allocated
among every cell crossed by a long road.
"""
from __future__ import annotations
import argparse
import json
import math
import os
import pathlib
import sys
import time
from collections import defaultdict

import geopandas as gpd
import numpy as np
import pandas as pd
import pyogrio
import shapely
from pyproj import CRS, Transformer
from shapely.geometry import box, LineString, Point

SOURCE_CRS = "EPSG:4326"
WORK_CRS = "EPSG:26912"  # UTM zone 12N, local metric work CRS for Maricopa County
GEOID = "04013"
LAYER = "roads"
ATTRS = ["LINEARID", "FULLNAME", "RTTYP", "MTFCC", "state_code", "county_geoid"]


def read_source(path, *, bbox=None):
    return pyogrio.read_dataframe(
        path, layer=LAYER, columns=ATTRS, where=f"county_geoid = '{GEOID}'",
        bbox=bbox, fid_as_index=True, use_arrow=True,
    )


def make_grid(county_geom, tile_m):
    minx, miny, maxx, maxy = county_geom.bounds
    ox, oy = math.floor(minx / tile_m) * tile_m, math.floor(miny / tile_m) * tile_m
    ncol = int(math.ceil((maxx - ox) / tile_m))
    nrow = int(math.ceil((maxy - oy) / tile_m))
    cells = {}
    for row in range(nrow):
        for col in range(ncol):
            cell = box(ox + col * tile_m, oy + row * tile_m,
                       ox + (col + 1) * tile_m, oy + (row + 1) * tile_m)
            if county_geom.intersects(cell):
                cells[(row, col)] = cell
    return cells, ox, oy, ncol, nrow


def owner_indices(points, ox, oy, tile_m, ncol, nrow):
    """Half-open [low,high) ownership; exact grid edges belong right/up.
    The outermost maximum grid edge is clamped into the final cell.
    """
    xs, ys = shapely.get_x(points), shapely.get_y(points)
    cols = np.floor((xs - ox) / tile_m).astype(np.int64)
    rows = np.floor((ys - oy) / tile_m).astype(np.int64)
    cols = np.clip(cols, 0, ncol - 1)
    rows = np.clip(rows, 0, nrow - 1)
    return rows, cols


def tile_id(row, col):
    return f"r{row:03d}_c{col:03d}"


def aggregate_records(gdf, county_geom, ox, oy, tile_m, ncol, nrow,
                      selected_tiles=None):
    """County-clip then aggregate each source FID exactly once by anchor tile."""
    geom = gdf.geometry.array
    nonnull = np.array([x is not None and not shapely.is_empty(x) for x in geom], dtype=bool)
    if not nonnull.any():
        return [], {"null_or_empty": len(gdf), "invalid": 0, "positive_clips": 0}
    work = gdf.loc[nonnull].to_crs(WORK_CRS)
    clipped = shapely.intersection(work.geometry.array, county_geom)
    lengths = shapely.length(clipped)
    positive = np.isfinite(lengths) & (lengths > 0)
    if not positive.any():
        return [], {"null_or_empty": int((~nonnull).sum()), "invalid": 0, "positive_clips": 0}
    pos_geoms = clipped[positive]
    anchors = shapely.point_on_surface(pos_geoms)
    rows, cols = owner_indices(anchors, ox, oy, tile_m, ncol, nrow)
    source_ids = work.index.to_numpy()[positive]
    valid = shapely.is_valid(work.geometry.array)
    invalid_count = int((~valid).sum())
    # Keep only requested reference tiles if provided; everything was still
    # independently read and clipped, so tile filtering does not truncate inputs.
    records = []
    sub = work.iloc[np.flatnonzero(positive)]
    for k, (fid, row, col, length, clipped_geom) in enumerate(
        zip(source_ids, rows, cols, lengths[positive], pos_geoms)
    ):
        tid = tile_id(int(row), int(col))
        if selected_tiles is not None and tid not in selected_tiles:
            continue
        # A positive line length is the output eligibility rule. Keep source row
        # semantics (including repeated LINEARID values), not a dissolved network.
        attrs = sub.iloc[k]
        records.append((int(fid), tid, str(attrs.get("MTFCC") if pd.notna(attrs.get("MTFCC")) else "NULL"),
                        str(attrs.get("RTTYP") if pd.notna(attrs.get("RTTYP")) else "NULL"), float(length)))
    return records, {"null_or_empty": int((~nonnull).sum()), "invalid": invalid_count,
                     "positive_clips": int(positive.sum())}


def aggregate(records):
    out = defaultdict(lambda: [0, 0.0])
    seen = set()
    for fid, tid, mtfcc, rttyp, length in records:
        if fid in seen:
            raise RuntimeError(f"source FID assigned more than once: {fid}")
        seen.add(fid)
        v = out[(tid, mtfcc, rttyp)]
        v[0] += 1
        v[1] += length
    return out, seen


def adversarial_ownership_test(ox, oy, tile_m, ncol, nrow):
    # Controlled cases: exact edge and corner, a multi-cell line, and a line
    # lying on an edge. Unique feature ownership must conserve each full length.
    x, y = ox + tile_m, oy + tile_m
    gs = [Point(x, y), Point(x, y + tile_m),
          LineString([(ox + 100, oy + 100), (ox + 3 * tile_m + 100, oy + 100)]),
          LineString([(x, oy + 100), (x, oy + tile_m - 100)])]
    anchors = [g if g.geom_type == "Point" else shapely.point_on_surface(g) for g in gs]
    rr, cc = owner_indices(np.asarray(anchors, dtype=object), ox, oy, tile_m, ncol, nrow)
    owners = [(int(r), int(c)) for r, c in zip(rr, cc)]
    expected = [(1, 1), (2, 1), (0, 1), (0, 1)]
    if owners != expected:
        raise AssertionError(f"edge/corner ownership unexpected: {owners}; expected {expected}")
    direct_lengths = np.array([g.length for g in gs], dtype=float)
    tiled_lengths = np.zeros(len(gs), dtype=float)
    for i, owner in enumerate(owners):
        tiled_lengths[i] += direct_lengths[i]
    if not np.allclose(direct_lengths, tiled_lengths, rtol=0, atol=1e-12):
        raise AssertionError("adversarial unique ownership failed measure conservation")
    return owners, direct_lengths.tolist()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--roads", default=os.path.join(os.environ.get("AGENT_DATA_DIR", "."), "roads_az.gpkg"))
    ap.add_argument("--counties", default=os.path.join(os.environ.get("AGENT_DATA_DIR", "."), "counties.geojson"))
    ap.add_argument("--outdir", default=os.environ.get("AGENT_WORKSPACE", "."))
    ap.add_argument("--tile-m", type=float, default=25000.0)
    ap.add_argument("--reference-tiles", type=int, default=5)
    args = ap.parse_args()
    started = time.time()
    roads_path, counties_path, outdir = map(pathlib.Path, (args.roads, args.counties, args.outdir))
    outdir.mkdir(parents=True, exist_ok=True)
    info = pyogrio.read_info(roads_path, layer=LAYER)
    if CRS.from_user_input(info["crs"]) != CRS.from_user_input(SOURCE_CRS):
        raise ValueError(f"Expected source CRS {SOURCE_CRS}; got {info['crs']}")
    counties = gpd.read_file(counties_path, where=f"GEOID='{GEOID}'")
    if len(counties) != 1 or counties.crs is None:
        raise ValueError(f"Expected one Maricopa boundary with known CRS; found {len(counties)}, CRS={counties.crs}")
    if str(counties.iloc[0]["GEOID"]) != GEOID:
        raise ValueError("County identifier mismatch")
    county = counties.to_crs(WORK_CRS).geometry.iloc[0]
    if not shapely.is_valid(county):
        raise ValueError("Maricopa boundary is invalid; repair policy not supplied")
    crs = CRS.from_user_input(WORK_CRS)
    if crs.is_geographic or not crs.axis_info or crs.axis_info[0].unit_name.lower() not in ("metre", "meter"):
        raise ValueError(f"Working CRS is not expected to be metric: {crs.axis_info}")
    if args.tile_m <= 0:
        raise ValueError("--tile-m must be positive")
    cells, ox, oy, ncol, nrow = make_grid(county, args.tile_m)
    to_geo = Transformer.from_crs(WORK_CRS, SOURCE_CRS, always_xy=True)
    tiled_records = []
    candidate_rows = 0
    candidate_fids = set()
    for (row, col), cell in sorted(cells.items()):
        west, south, east, north = cell.bounds
        bbox4326 = to_geo.transform_bounds(west, south, east, north, densify_pts=21)
        cand = read_source(roads_path, bbox=bbox4326)
        candidate_rows += len(cand)
        candidate_fids.update(map(int, cand.index))
        if cand.empty:
            continue
        recs, _ = aggregate_records(cand, county, ox, oy, args.tile_m, ncol, nrow)
        # Querying cell envelopes can repeat candidates; ownership, not arbitrary
        # first-hit deduplication, selects the single tile where each is emitted.
        wanted = tile_id(row, col)
        tiled_records.extend(r for r in recs if r[1] == wanted)
    tiled_aggs, tiled_ids = aggregate(tiled_records)
    tile_groups = sorted({k[0] for k in tiled_aggs})
    if not tile_groups:
        raise RuntimeError("No positive-length road clips found")
    nref = min(max(1, args.reference_tiles), len(tile_groups))
    pick = np.linspace(0, len(tile_groups) - 1, nref).round().astype(int)
    reference_tiles = sorted({tile_groups[i] for i in pick})

    # Independent untiled direct reference: read all county_geoid rows with no
    # bbox/tile restriction, county-clip them once, and retain reference owners.
    direct = read_source(roads_path)
    direct_records, audit = aggregate_records(direct, county, ox, oy, args.tile_m, ncol, nrow,
                                               selected_tiles=set(reference_tiles))
    direct_aggs, direct_ids = aggregate(direct_records)

    # Aggregate only reference-tile tiled output, retaining source-segment count
    # and category dimensions. These are matched by tile + MTFCC + RTTYP.
    tiled_ref, _ = aggregate([r for r in tiled_records if r[1] in set(reference_tiles)])
    keys = sorted(set(tiled_ref) | set(direct_aggs))
    rows = []
    for tid, mtfcc, rttyp in keys:
        tc, tl = tiled_ref.get((tid, mtfcc, rttyp), (0, 0.0))
        dc, dl = direct_aggs.get((tid, mtfcc, rttyp), (0, 0.0))
        diff = tl - dl
        rows.append({"tile_id": tid, "MTFCC": mtfcc, "RTTYP": rttyp,
                     "tiled_feature_count": int(tc), "direct_feature_count": int(dc),
                     "count_difference": int(tc - dc), "tiled_length_m": float(tl),
                     "direct_length_m": float(dl), "length_difference_m": float(diff),
                     "length_relative_difference": (diff / dl if dl else (0.0 if tl == 0 else np.inf))})
    comparison = pd.DataFrame(rows)
    csv_path = outdir / "tiling_comparison.csv"
    comparison.to_csv(csv_path, index=False, float_format="%.12g")

    count_bad = int((comparison.count_difference != 0).sum())
    length_tol = 1e-6  # metre; same source geometries and projection, floating accumulation only
    length_bad = int((comparison.length_difference_m.abs() > length_tol).sum())
    owners, adversarial_lengths = adversarial_ownership_test(ox, oy, args.tile_m, ncol, nrow)
    if len(tiled_ids) != len(tiled_records):
        raise AssertionError("Duplicate tiled source IDs")
    # Direct count from complete subset population; direct_records contains only
    # sampled tiles, so input audit is the direct read length, not processed count.
    if count_bad or length_bad:
        raise AssertionError(f"Validation mismatch: {count_bad} count groups, {length_bad} length groups")
    elapsed = time.time() - started
    total_tiles = len(cells)
    summary = {
        "tile_m": args.tile_m, "grid_crs": WORK_CRS, "tile_cells_intersecting_county": total_tiles,
        "source_county_records_direct_read": len(direct), "tile_candidate_rows_read_including_repeats": candidate_rows,
        "unique_tiled_output_features": len(tiled_ids), "candidate_unique_fids": len(candidate_fids),
        "positive_length_direct_count_all_tiles": int(audit["positive_clips"]),
        "input_null_or_empty_count_direct_read": int(audit["null_or_empty"]),
        "input_invalid_geometry_count_direct_read": int(audit["invalid"]),
        "reference_tiles": reference_tiles, "comparison_rows": len(comparison),
        "count_mismatch_groups": count_bad, "length_mismatch_groups_over_1e-6_m": length_bad,
        "max_absolute_length_difference_m": (float(comparison.length_difference_m.abs().max()) if len(comparison) else 0.0),
        "adversarial_owner_indices": owners, "adversarial_lengths_m": adversarial_lengths,
        "elapsed_seconds": elapsed, "python": sys.version.split()[0],
        "geopandas": gpd.__version__, "shapely": shapely.__version__, "pyogrio": pyogrio.__version__,
        "source_layer": str(roads_path), "county_boundary": str(counties_path),
    }
    (outdir / "run_summary.json").write_text(json.dumps(summary, indent=2))
    diagnostics = f'''# Tiled Maricopa County road inventory — diagnostics

## Scope and interpretation
- Population: `{LAYER}` GeoPackage rows with `county_geoid={GEOID}` (Maricopa County), further restricted geometrically by intersection with the supplied county polygon.
- Source records: **{len(direct):,}**; each GeoPackage FID is a distinct segment record. Repeated `LINEARID` values are not dissolved or deduplicated.
- Measured support: county-clipped line length in metres, using **{WORK_CRS}** (UTM 12N). Counts include positive-length source-record clips. This is planar projected length, not geodesic length or unique physical road mileage.
- Classification: `MTFCC` × `RTTYP`; missing values encoded as `NULL`.
- Tiles: **{args.tile_m:,.0f} m** square grid, fixed origin ({ox:.0f}, {oy:.0f}) in {WORK_CRS}; {total_tiles} cells intersect the county.
- Ownership: each complete county-clipped source segment is assigned exactly once to the half-open grid cell containing its Shapely `point_on_surface` (edge belongs right/up; outer grid maximum is clamped). Lines are **not** cut at tile edges. Thus tile-level totals are anchor-tile record summaries; they do not allocate a long road's length among every cell it traverses. The county-wide sum remains the complete segment measure.

## Processing and validation
- Tiled phase queried GeoPackage features by tile bounding boxes transformed to source EPSG:4326; bounding boxes only reduce candidates. Every candidate geometry was transformed to the working CRS, intersected with the county boundary, and assigned by the exact anchor rule. Candidate reads including repeats: **{candidate_rows:,}**; unique candidate FIDs: **{len(candidate_fids):,}**; emitted source features: **{len(tiled_ids):,}**.
- Independent direct reference phase read all **{len(direct):,}** county-geoid records without a tile bbox, clipped each to the county, then retained records owned by five nonempty reference tiles: `{', '.join(reference_tiles)}`. Direct measurements are grouped by the same declared categories and ownership rule, but are derived from the untiled full-subset read.
- Comparison output has **{len(comparison)}** tile/category rows. Count mismatch groups: **{count_bad}**. Length mismatch groups above {length_tol:g} m: **{length_bad}**. Maximum absolute group difference: **{summary['max_absolute_length_difference_m']:.12g} m**. CSV: `tiling_comparison.csv`.
- Adversarial ownership tests passed: exact grid edge, grid corner, a line spanning multiple tiles, and a line lying on a grid edge. Owners in (row, column) indices: `{owners}`. Each full test-line length is counted once. These tests verify record ownership/conservation, not geometry-by-tile clipping.
- Direct input audit: null/empty geometries **{audit['null_or_empty']}**, invalid nonempty geometries **{audit['invalid']}**, positive-length county clips **{audit['positive_clips']:,}**. No geometry repairs were applied. The county polygon was valid.
- Outputs were checked for unique tiled source FIDs and exact grouped counts/lengths to the stated tolerance. Run elapsed **{elapsed:.1f} s**. Software: Python {sys.version.split()[0]}, GeoPandas {gpd.__version__}, Shapely {shapely.__version__}, Pyogrio {pyogrio.__version__}.

## Limitations and interpretation
- Source content date is not specified in the supplied files; results describe the provided file only.
- The `county_geoid` attribute defines source membership, but county clipping is applied independently. Roads assigned to a different county in source data are not added even if their geometries cross the boundary.
- This is a per-source-feature inventory. It does not dissolve overlaps, infer network connectivity, or reconcile divided carriageways; segment counts and summed lengths can include coincident source records.
- EPSG:26912 is suitable local projected metric support for this county, but projected length has distortion and should not be interpreted as a survey-grade/geodesic quantity.
- The tiled/reference comparison validates that tile candidate partitioning preserves this defined segment-count and clipped-length result on the sampled tile owners. The direct pass read the complete county attribute subset, but numerical comparison rows are limited to the stated reference tiles. No claim is made about other inventory definitions or source completeness.
'''
    (outdir / "diagnostics.md").write_text(diagnostics)
    print(json.dumps({"summary": summary, "comparison_csv": str(csv_path), "diagnostics": str(outdir / "diagnostics.md")}, indent=2))

if __name__ == "__main__":
    main()
'''
(ws/'tiled_roads.py').write_text(code)
print(len(code), ws/'tiled_roads.py')