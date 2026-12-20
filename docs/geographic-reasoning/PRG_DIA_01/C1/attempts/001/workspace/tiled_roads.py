#!/usr/bin/env python3
"""Tiled Maricopa County road length workflow with an untiled reference check.

Reads roads_az.gpkg and counties.geojson; writes a sampled feature-level
comparison CSV and diagnostics. Roads are clipped to the county and then to a
fixed metric grid. Each line fragment is emitted by exactly one tile using a
half-open ownership rule (left/bottom inclusive, right/top exclusive).
"""
from __future__ import annotations
import argparse
import math
import os
import platform
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import shapely
from pyproj import __version__ as pyproj_version

COUNTY_GEOID = "04013"  # Maricopa County, Arizona
WORK_CRS = "EPSG:26912"  # NAD83 / UTM zone 12N; metres, appropriate regional CRS
DEFAULT_TILE_SIZE_M = 20_000.0
DEFAULT_SAMPLE_SIZE = 1_000
ABS_TOL_M = 1e-4
REL_TOL = 1e-10


def line_parts(geometries):
    """Return lineal parts plus parent indexes, recursively, from geometry array."""
    if len(geometries) == 0:
        return np.empty(0, dtype=object), np.empty(0, dtype=np.int64)
    parts, parents = shapely.get_parts(geometries, return_index=True)
    # get_parts is one level only; recursively expand nested Multi*/GeometryCollection.
    output_parts, output_parents = [], []
    while len(parts):
        type_ids = shapely.get_type_id(parts)
        keep_line = np.isin(type_ids, [shapely.GeometryType.LINESTRING,
                                       shapely.GeometryType.LINEARRING])
        if np.any(keep_line):
            output_parts.append(parts[keep_line])
            output_parents.append(parents[keep_line])
        expand = np.isin(type_ids, [shapely.GeometryType.MULTIPOINT,
                                    shapely.GeometryType.MULTILINESTRING,
                                    shapely.GeometryType.MULTIPOLYGON,
                                    shapely.GeometryType.GEOMETRYCOLLECTION])
        if not np.any(expand):
            break
        child_parts, child_index = shapely.get_parts(parts[expand], return_index=True)
        parent_expand = parents[expand]
        parts, parents = child_parts, parent_expand[child_index]
    if not output_parts:
        return np.empty(0, dtype=object), np.empty(0, dtype=np.int64)
    return np.concatenate(output_parts), np.concatenate(output_parents)


def run(data_dir: Path, out_dir: Path, tile_size_m: float, sample_size: int,
        seed: int) -> None:
    if tile_size_m <= 0:
        raise ValueError("tile size must be positive")
    out_dir.mkdir(parents=True, exist_ok=True)
    roads_path = data_dir / "roads_az.gpkg"
    counties_path = data_dir / "counties.geojson"
    if not roads_path.exists() or not counties_path.exists():
        raise FileNotFoundError(f"Expected {roads_path} and {counties_path}")

    counties = gpd.read_file(counties_path)
    if counties.crs is None:
        raise ValueError("County boundary CRS is missing")
    county_rows = counties.loc[counties["GEOID"].astype(str) == COUNTY_GEOID]
    if len(county_rows) != 1:
        raise ValueError(f"Expected one county GEOID {COUNTY_GEOID}, found {len(county_rows)}")
    county_geom = county_rows.to_crs(WORK_CRS).geometry.iloc[0]
    if county_geom.is_empty or not county_geom.is_valid:
        raise ValueError("Maricopa county geometry is empty or invalid")

    # Attribute pushdown keeps the large statewide source read manageable.
    roads = gpd.read_file(
        roads_path, layer="roads",
        where=f"county_geoid = '{COUNTY_GEOID}' AND state_code = 'AZ'",
        columns=["LINEARID", "FULLNAME", "RTTYP", "MTFCC", "state_code", "county_geoid"],
    )
    input_count = len(roads)
    if roads.crs is None:
        raise ValueError("Road source CRS is missing")
    if input_count == 0:
        raise ValueError("No Maricopa County roads selected")
    missing_geom = int(roads.geometry.isna().sum())
    empty_geom = int(roads.geometry.is_empty.sum())
    invalid_geom = int((~roads.geometry.is_valid & roads.geometry.notna()).sum())
    if missing_geom or empty_geom or invalid_geom:
        raise ValueError(f"Unexpected road geometry quality: null={missing_geom}, empty={empty_geom}, invalid={invalid_geom}")
    roads = roads.to_crs(WORK_CRS).reset_index(drop=True)
    roads["source_id"] = np.arange(input_count, dtype=np.int64)

    # Direct reference: exact county intersection, then a planar length in metres.
    county_clipped = shapely.intersection(roads.geometry.array, county_geom)
    direct_m = np.asarray(shapely.length(county_clipped), dtype=float)
    # Track lineal feature outputs only. Polygon/point remnants do not contribute road length.
    clipped_parts, part_parent = line_parts(county_clipped)
    lineal_m = np.bincount(part_parent, weights=shapely.length(clipped_parts), minlength=input_count)
    direct_m = lineal_m

    # Stable, reproducible subset includes a seeded random sample from all source rows.
    n_sample = min(max(0, sample_size), input_count)
    rng = np.random.default_rng(seed)
    sample_ids = np.sort(rng.choice(input_count, size=n_sample, replace=False)) if n_sample else np.array([], dtype=int)

    # Fixed grid origin is (0,0) in the working CRS; extent comes from county bounds.
    minx, miny, maxx, maxy = county_geom.bounds
    ix0, iy0 = math.floor(minx / tile_size_m), math.floor(miny / tile_size_m)
    ix1, iy1 = math.floor(maxx / tile_size_m), math.floor(maxy / tile_size_m)
    sindex = gpd.GeoSeries(county_clipped, crs=WORK_CRS).sindex
    tiled_m = np.zeros(input_count, dtype=float)
    tiles_processed = 0
    candidate_pairs = 0
    line_fragments = 0
    emitted_fragments = 0
    zero_length_candidates = 0

    for iy in range(iy0, iy1 + 1):
        y0, y1 = iy * tile_size_m, (iy + 1) * tile_size_m
        for ix in range(ix0, ix1 + 1):
            x0, x1 = ix * tile_size_m, (ix + 1) * tile_size_m
            tile = shapely.box(x0, y0, x1, y1)
            # Spatial index is candidate generation; exact tile intersection follows.
            ids = np.asarray(sindex.query(tile, predicate="intersects"), dtype=np.int64)
            if ids.size == 0:
                continue
            tiles_processed += 1
            candidate_pairs += int(ids.size)
            clipped = shapely.intersection(county_clipped[ids], tile)
            parts, parent = line_parts(clipped)
            if len(parts) == 0:
                continue
            part_ids = ids[parent]
            lens = np.asarray(shapely.length(parts), dtype=float)
            line_fragments += len(parts)
            # Only exact boundary-coincident fragments can have positive-length
            # overlap between closed tile boxes. Assign east/north-edge fragments
            # to the adjacent tile; retain all crossing/interior fragments here.
            bounds = shapely.bounds(parts)
            edge_eps = 1e-8  # metres; only numerical equality at the grid edge
            vertical_east = (np.abs(bounds[:, 0] - bounds[:, 2]) <= edge_eps) & (np.abs(bounds[:, 0] - x1) <= edge_eps)
            horizontal_north = (np.abs(bounds[:, 1] - bounds[:, 3]) <= edge_eps) & (np.abs(bounds[:, 1] - y1) <= edge_eps)
            owned = ~(vertical_east | horizontal_north)
            zero_length_candidates += int(np.count_nonzero((~owned) & (lens <= ABS_TOL_M)))
            if np.any(owned):
                emitted_fragments += int(owned.sum())
                tiled_m += np.bincount(part_ids[owned], weights=lens[owned], minlength=input_count)

    abs_diff = np.abs(tiled_m - direct_m)
    allowed = np.maximum(ABS_TOL_M, np.abs(direct_m) * REL_TOL)
    passed = abs_diff <= allowed
    comp = pd.DataFrame({
        "source_id": sample_ids,
        "LINEARID": roads["LINEARID"].to_numpy()[sample_ids],
        "FULLNAME": roads["FULLNAME"].to_numpy()[sample_ids],
        "RTTYP": roads["RTTYP"].to_numpy()[sample_ids],
        "MTFCC": roads["MTFCC"].to_numpy()[sample_ids],
        "direct_length_m": direct_m[sample_ids],
        "tiled_length_m": tiled_m[sample_ids],
        "absolute_difference_m": abs_diff[sample_ids],
        "tolerance_m": allowed[sample_ids],
        "passed": passed[sample_ids],
    })
    csv_path = out_dir / "tiling_comparison.csv"
    comp.to_csv(csv_path, index=False, float_format="%.12g")

    max_abs = float(abs_diff.max(initial=0.0))
    mean_abs = float(abs_diff.mean())
    total_direct = float(direct_m.sum())
    total_tiled = float(tiled_m.sum())
    total_abs_diff = abs(total_direct - total_tiled)
    report = f"""# Tiled road inventory diagnostics — Maricopa County, Arizona

## Run configuration
- Input road file: `{roads_path}` (layer `roads`); county file: `{counties_path}`.
- County filter: state `AZ`, county GEOID `{COUNTY_GEOID}` (Maricopa County).
- Working CRS: `{WORK_CRS}` (metres); measurement: planar 2D line length.
- Tile grid: {tile_size_m:g} m square, fixed origin (0, 0) in the working CRS.
- County boundary: exact intersection before tiling. Tile fragments are exact intersections with tile boxes.
- Ownership: tile boxes are closed for intersection; positive-length components coincident with an east or north tile edge are omitted from that tile and retained by the adjacent tile. This gives lower/left-inclusive ownership for boundary-aligned fragments and prevents duplicate line length.
- Validation sample: seeded random sample of {n_sample:,} of {input_count:,} selected source features (seed {seed}); CSV records one comparison per sampled source row.
- Agreement criterion: absolute error <= max({ABS_TOL_M:g} m, direct length × {REL_TOL:g}).

## Data and execution diagnostics
- County-filtered input features: {input_count:,}.
- Road geometries: null {missing_geom}, empty {empty_geom}, invalid {invalid_geom}; invalid/null/empty inputs cause a hard failure.
- Features with positive county-clipped line length: {int(np.count_nonzero(direct_m > 0)):,}; features with zero line length after clipping: {int(np.count_nonzero(direct_m == 0)):,}.
- Grid dimensions covering county bounds: {ix1-ix0+1} columns × {iy1-iy0+1} rows; nonempty tiles processed: {tiles_processed:,}.
- Candidate feature/tile pairs: {candidate_pairs:,}; line fragments considered: {line_fragments:,}; owned fragments measured: {emitted_fragments:,}.
- Non-owned zero/tolerance-length fragments observed: {zero_length_candidates:,}.

## Direct-versus-tiled validation
- Sample comparisons passed: {int(passed[sample_ids].sum())}/{n_sample}.
- Sample failures: {int((~passed[sample_ids]).sum())}.
- Maximum absolute difference across all selected features: {max_abs:.12g} m; mean: {mean_abs:.12g} m.
- Direct total county-clipped road length: {total_direct:.12g} m ({total_direct/1000:.9f} km).
- Tiled total: {total_tiled:.12g} m ({total_tiled/1000:.9f} km).
- Absolute total difference: {total_abs_diff:.12g} m.
- All-feature agreement under the same tolerance: {int(passed.sum())}/{input_count}; failures: {int((~passed).sum())}.
- Comparison CSV: `{csv_path}`.

## Interpretation and limitations
The direct reference applies the same county-boundary clipping and projected length calculation to each original feature without partitioning. Tiled values sum lineal tile fragments back by an internal source-row identifier. Exact grid-edge line fragments are assigned once using the documented east/north-edge rule; ordinary crossing fragments are not discarded based on a representative-point test. The CSV is a deterministic random reference subset; all-feature totals and tolerances are also checked in memory and summarized here. Input `LINEARID` is retained as descriptive output but is not assumed unique. Lengths are 2D projected lengths, not geodesic lengths or travel distance; source road class filtering is not applied. County-code preselection depends on the source attributes being correctly populated. Only requested deliverables are written; no full feature inventory is exported.

## Software
- Python {platform.python_version()}; GeoPandas {gpd.__version__}; Shapely {shapely.__version__}; PyProj {pyproj_version}; pandas {pd.__version__}; NumPy {np.__version__}.
"""
    (out_dir / "diagnostics.md").write_text(report, encoding="utf-8")
    if not passed.all():
        raise RuntimeError(f"Tiled/direct validation failed for {int((~passed).sum())} features; see {out_dir / 'diagnostics.md'}")
    print(f"Wrote {csv_path} ({len(comp)} rows) and {out_dir / 'diagnostics.md'}")
    print(f"Input={input_count}; tiles={tiles_processed}; max_abs_diff_m={max_abs:.12g}; total_diff_m={total_abs_diff:.12g}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path(os.environ.get("AGENT_DATA_DIR", "Data")))
    parser.add_argument("--out-dir", type=Path, default=Path(os.environ.get("AGENT_WORKSPACE", ".")))
    parser.add_argument("--tile-size-m", type=float, default=DEFAULT_TILE_SIZE_M)
    parser.add_argument("--sample-size", type=int, default=DEFAULT_SAMPLE_SIZE)
    parser.add_argument("--seed", type=int, default=20260617)
    args = parser.parse_args()
    run(args.data_dir, args.out_dir, args.tile_size_m, args.sample_size, args.seed)

if __name__ == "__main__":
    main()
