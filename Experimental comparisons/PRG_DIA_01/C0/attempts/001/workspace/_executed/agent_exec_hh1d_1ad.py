import os
w=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Tiled road-length inventory for Maricopa County, Arizona.

Input roads are selected by county_geoid=04013, reprojected to a local metre
CRS, clipped to the Census county polygon, and measured in kilometres. Tile
outputs partition positive-length linework; grid-edge-collinear fragments are
owned by the east/north tile to prevent double counting.
"""
from __future__ import annotations
import argparse
import hashlib
import math
import os
from pathlib import Path
import sys

import geopandas as gpd
import numpy as np
import pandas as pd
import pyogrio
import shapely
from shapely.geometry import box

COUNTY_GEOID = "04013"  # Maricopa County, Arizona
METRIC_CRS = "EPSG:26912"  # NAD83 / UTM zone 12N; units are metres
DEFAULT_TILE_SIZES = (5000, 10000, 20000, 40000)


def load_data(roads_path: Path, counties_path: Path):
    county_frame = gpd.read_file(counties_path)
    selected = county_frame.loc[county_frame["GEOID"].astype(str) == COUNTY_GEOID]
    if len(selected) != 1:
        raise ValueError(f"Expected one county GEOID {COUNTY_GEOID}; found {len(selected)}")
    county = selected.to_crs(METRIC_CRS).geometry.iloc[0]
    roads = pyogrio.read_dataframe(
        roads_path,
        where=f"county_geoid = '{COUNTY_GEOID}' AND state_code = 'AZ'",
        columns=["LINEARID", "FULLNAME", "RTTYP", "MTFCC", "county_geoid"],
    )
    if roads.crs is None:
        raise ValueError("Road layer has no CRS")
    roads = roads.to_crs(METRIC_CRS)
    roads = roads.loc[roads.geometry.notna() & ~roads.geometry.is_empty].copy()
    return roads.reset_index(drop=True), county


def direct_measure(geometries, county):
    """Reference measurement: clip each source feature once to county boundary."""
    clipped = shapely.intersection(np.asarray(geometries, dtype=object), county)
    lengths = shapely.length(clipped)
    return clipped, lengths


def line_parts(geom):
    if geom is None or geom.is_empty:
        return
    if geom.geom_type in ("LineString", "LinearRing"):
        yield geom
    elif hasattr(geom, "geoms"):
        for part in geom.geoms:
            yield from line_parts(part)


def owned_length(geom, xmin, ymin, xmax, ymax, last_col, last_row):
    """Length in a tile, assigning seam-collinear line parts once only."""
    total = 0.0
    tol = 1e-7  # projected metres; accommodates overlay rounding only
    for part in line_parts(geom):
        if part.length <= 0:
            continue
        coords = np.asarray(part.coords)
        on_right = (not last_col and np.all(np.abs(coords[:, 0] - xmax) <= tol))
        on_top = (not last_row and np.all(np.abs(coords[:, 1] - ymax) <= tol))
        if on_right or on_top:
            continue
        total += part.length
    return total


def tile_measure(roads, county, tile_size_m):
    """Clip road candidates to county-intersected grid tiles and sum line lengths."""
    if tile_size_m <= 0:
        raise ValueError("Tile size must be positive")
    geoms = roads.geometry.reset_index(drop=True)
    sindex = gpd.GeoSeries(geoms, crs=roads.crs).sindex
    minx, miny, maxx, maxy = county.bounds
    ncols = max(1, math.ceil((maxx - minx) / tile_size_m))
    nrows = max(1, math.ceil((maxy - miny) / tile_size_m))
    total_m = 0.0
    touched_features = set()
    occupied_tiles = 0
    for col in range(ncols):
        x0 = minx + col * tile_size_m
        x1 = min(x0 + tile_size_m, maxx)
        for row in range(nrows):
            y0 = miny + row * tile_size_m
            y1 = min(y0 + tile_size_m, maxy)
            tile = box(x0, y0, x1, y1)
            mask = shapely.intersection(tile, county)
            if mask.is_empty:
                continue
            indices = sindex.query(mask, predicate="intersects")
            if len(indices) == 0:
                continue
            occupied_tiles += 1
            touched_features.update(map(int, indices))
            fragments = shapely.intersection(np.asarray(geoms.iloc[indices], dtype=object), mask)
            total_m += sum(owned_length(f, x0, y0, x1, y1,
                                        col == ncols - 1, row == nrows - 1)
                           for f in fragments)
    return {"length_m": float(total_m), "features_touched": len(touched_features),
            "occupied_tiles": occupied_tiles, "tile_count": ncols * nrows}


def stable_sample(frame, n):
    valid = frame.loc[frame["LINEARID"].notna()].copy()
    if n <= 0 or len(valid) <= n:
        return valid
    # Deterministic pseudo-random sample independent of input row ordering.
    valid["_key"] = valid["LINEARID"].map(
        lambda value: hashlib.sha256(str(value).encode("utf-8")).hexdigest())
    return valid.nsmallest(n, "_key").drop(columns="_key").reset_index(drop=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--roads", type=Path, default=Path(os.environ.get("AGENT_DATA_DIR", ".")) / "roads_az.gpkg")
    ap.add_argument("--counties", type=Path, default=Path(os.environ.get("AGENT_DATA_DIR", ".")) / "counties.geojson")
    ap.add_argument("--outdir", type=Path, default=Path(os.environ.get("AGENT_WORKSPACE", ".")))
    ap.add_argument("--sample-size", type=int, default=500)
    ap.add_argument("--tile-sizes-m", type=int, nargs="+", default=list(DEFAULT_TILE_SIZES))
    args = ap.parse_args()
    args.outdir.mkdir(parents=True, exist_ok=True)

    roads, county = load_data(args.roads, args.counties)
    if roads.empty:
        raise RuntimeError("No source roads matched Maricopa County")
    # Independent direct reference, computed for all county-attributed roads.
    direct_geoms, direct_lengths = direct_measure(roads.geometry, county)
    positive = np.isfinite(direct_lengths) & (direct_lengths > 0)
    direct_total_m = float(np.sum(direct_lengths[positive]))
    sample = stable_sample(roads.loc[positive].reset_index(drop=True), args.sample_size)
    sample_clip, sample_lengths = direct_measure(sample.geometry, county)
    sample_total_m = float(np.sum(sample_lengths))

    rows = []
    for size in sorted(set(args.tile_sizes_m)):
        tiled = tile_measure(sample, county, size)
        diff_m = tiled["length_m"] - sample_total_m
        rows.append({
            "scope": "reference_subset", "tile_size_m": size,
            "reference_features": len(sample), "tiled_features_touched": tiled["features_touched"],
            "occupied_tiles": tiled["occupied_tiles"], "total_tiles": tiled["tile_count"],
            "direct_km": sample_total_m / 1000, "tiled_km": tiled["length_m"] / 1000,
            "difference_m": diff_m, "absolute_difference_m": abs(diff_m),
            "absolute_difference_pct": (abs(diff_m) / sample_total_m * 100 if sample_total_m else 0),
        })

    default_size = 10000 if 10000 in args.tile_sizes_m else sorted(set(args.tile_sizes_m))[0]
    full_tiled = tile_measure(roads, county, default_size)
    full_diff = full_tiled["length_m"] - direct_total_m
    rows.append({
        "scope": "all_county_attributed_roads", "tile_size_m": default_size,
        "reference_features": int(positive.sum()), "tiled_features_touched": full_tiled["features_touched"],
        "occupied_tiles": full_tiled["occupied_tiles"], "total_tiles": full_tiled["tile_count"],
        "direct_km": direct_total_m / 1000, "tiled_km": full_tiled["length_m"] / 1000,
        "difference_m": full_diff, "absolute_difference_m": abs(full_diff),
        "absolute_difference_pct": (abs(full_diff) / direct_total_m * 100 if direct_total_m else 0),
    })
    comparison = pd.DataFrame(rows)
    comparison.to_csv(args.outdir / "tiling_comparison.csv", index=False, float_format="%.9f")

    # Additional reconciliation / input facts recorded for auditability.
    clipped_feature_count = int(positive.sum())
    zero_clips = len(roads) - clipped_feature_count
    pct = abs(full_diff) / direct_total_m * 100 if direct_total_m else 0
    passed = abs(full_diff) <= max(0.01, direct_total_m * 1e-9)
    md = f"""# Maricopa County tiled road inventory diagnostics

## Method and inputs
- County: Maricopa County, Arizona (GEOID `{COUNTY_GEOID}`), boundary from `counties.geojson`.
- Roads: `roads_az.gpkg`, filtered to `state_code=AZ` and `county_geoid={COUNTY_GEOID}` ({len(roads):,} source features read-only).
- Measurement CRS: `{METRIC_CRS}` (metres); lengths are planar UTM lengths converted to kilometres.
- Tile workflow: county-bounds grid with {default_size:,} m cells; each tile is intersected with the county polygon, spatially queries candidate roads, clips them to that tile mask, and sums positive line length. Collinear segments on internal east/north tile edges are assigned once (to the east/north tile).
- Reference: direct source-road intersection with the full county polygon, not tile-summed. A deterministic SHA-256 ranked subset of {len(sample):,} positive-length features is compared at each requested tile size.

## Results
- Source features read: **{len(roads):,}**; positive-length county clips: **{clipped_feature_count:,}**; no positive-length county clip: **{zero_clips:,}**.
- Direct all-feature length: **{direct_total_m/1000:,.6f} km**.
- Tiled all-feature length ({default_size:,} m): **{full_tiled['length_m']/1000:,.6f} km** across {full_tiled['occupied_tiles']:,} occupied of {full_tiled['tile_count']:,} grid cells.
- All-feature difference (tiled − direct): **{full_diff:.9f} m** ({pct:.9g}%).
- Reconciliation tolerance: 0.01 m or 1e-9 of direct total, whichever is larger. **{'PASS' if passed else 'FAIL'}**.
- Full subset-by-tile-size statistics are in `tiling_comparison.csv`.

## Interpretation and limitations
The reference comparison checks that the tiled partition preserves the sum of direct county-clipped line lengths; it does not establish positional accuracy of the source road centerlines or that county attribution is complete. The inventory includes only features carrying the county's source `county_geoid`; the workflow clips those geometries to the supplied county polygon to remove any overhang. UTM lengths are suitable for this local county-scale inventory but are planar approximations, not geodesic lengths. Lengths are centerline kilometres, not road-lane kilometres. The input files were not modified.
"""
    (args.outdir / "diagnostics.md").write_text(md, encoding="utf-8")
    print(f"Wrote {args.outdir / 'tiling_comparison.csv'}")
    print(f"Wrote {args.outdir / 'diagnostics.md'}")
    print(f"direct_km={direct_total_m/1000:.9f} tiled_km={full_tiled['length_m']/1000:.9f} diff_m={full_diff:.9f} pass={passed}")
    if not passed:
        sys.exit(2)

if __name__ == "__main__":
    main()
'''
open(os.path.join(w,'tiled_roads.py'),'w').write(script)
print(os.path.join(w,'tiled_roads.py'),len(script))