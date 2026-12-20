from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
p.write_text('''#!/usr/bin/env python3
"""Compare Centre County land-cover histograms using one crop vs tiled windows.

Inputs default to AGENT_DATA_DIR/landcover_pa.tif and counties.geojson;
outputs default to AGENT_WORKSPACE. County inclusion uses pixel-center
(rasterio all_touched=False) semantics, and raster-invalid/nodata pixels are
excluded. Both methods operate on the source raster grid without resampling.
"""
from __future__ import annotations
import argparse
import csv
import json
import os
import time
from pathlib import Path

import numpy as np
import rasterio
from rasterio.features import geometry_mask
from rasterio.windows import Window
from pyproj import CRS, Transformer
from shapely.geometry import shape, mapping
from shapely.ops import transform as transform_geometry


def county_geometry(vector_path: Path, raster_crs) -> dict:
    data = json.loads(vector_path.read_text())
    matches = [f for f in data["features"]
               if str(f.get("properties", {}).get("GEOID", "")) == "42027"]
    if len(matches) != 1:
        raise ValueError(f"Expected one Centre County GEOID 42027; found {len(matches)}")
    source_crs = data.get("crs", {}).get("properties", {}).get("name", "OGC:CRS84")
    geom = shape(matches[0]["geometry"])
    if not geom.is_valid:
        raise ValueError("Centre County boundary geometry is invalid")
    src = CRS.from_user_input(source_crs)
    dst = CRS.from_user_input(raster_crs)
    if src != dst:
        tx = Transformer.from_crs(src, dst, always_xy=True)
        geom = transform_geometry(tx.transform, geom)
    return mapping(geom)


def county_pixel_window(ds, geom) -> Window:
    # Bound the polygon in integer pixel coordinates, then clip to the raster.
    left, bottom, right, top = rasterio.features.bounds(geom)
    t = ds.transform
    c0 = int(np.floor((left - t.c) / t.a))
    c1 = int(np.ceil((right - t.c) / t.a))
    r0 = int(np.floor((t.f - top) / -t.e))
    r1 = int(np.ceil((t.f - bottom) / -t.e))
    c0, r0 = max(0, c0), max(0, r0)
    c1, r1 = min(ds.width, c1), min(ds.height, r1)
    if c1 <= c0 or r1 <= r0:
        raise ValueError("County does not overlap raster")
    return Window(c0, r0, c1-c0, r1-r0)


def histogram_for_window(ds, geom, win) -> np.ndarray:
    arr = ds.read(1, window=win)
    valid = ds.read_masks(1, window=win) != 0
    inside = geometry_mask([geom], out_shape=arr.shape,
                           transform=ds.window_transform(win),
                           all_touched=False, invert=True)
    selected = arr[valid & inside]
    if selected.size and not np.issubdtype(selected.dtype, np.integer):
        raise TypeError("Expected integer land-cover class values")
    if selected.size and (selected.min() < 0 or selected.max() > 255):
        raise ValueError("This implementation expects class codes in uint8 range")
    return np.bincount(selected.astype(np.uint8, copy=False), minlength=256).astype(np.int64)


def direct_count(ds, geom, bounds_window) -> np.ndarray:
    """Read the county bounding crop once, then mask and histogram it."""
    return histogram_for_window(ds, geom, bounds_window)


def windowed_count(ds, geom, bounds_window, tile_size: int) -> np.ndarray:
    """Stream the county bounding crop in tile_size x tile_size pixel chunks."""
    out = np.zeros(256, dtype=np.int64)
    c0, r0 = int(bounds_window.col_off), int(bounds_window.row_off)
    c_end = c0 + int(bounds_window.width)
    r_end = r0 + int(bounds_window.height)
    for row in range(r0, r_end, tile_size):
        h = min(tile_size, r_end-row)
        for col in range(c0, c_end, tile_size):
            w = min(tile_size, c_end-col)
            tile = Window(col, row, w, h)
            out += histogram_for_window(ds, geom, tile)
    return out


def run(raster_path: Path, vector_path: Path, output_dir: Path, tile_size: int) -> None:
    if tile_size < 1:
        raise ValueError("tile_size must be positive")
    output_dir.mkdir(parents=True, exist_ok=True)
    with rasterio.open(raster_path) as ds:
        if ds.count < 1:
            raise ValueError("Raster has no bands")
        geom = county_geometry(vector_path, ds.crs)
        bounds_window = county_pixel_window(ds, geom)
        t0 = time.perf_counter()
        direct = direct_count(ds, geom, bounds_window)
        direct_seconds = time.perf_counter() - t0
        t0 = time.perf_counter()
        tiled = windowed_count(ds, geom, bounds_window, tile_size)
        window_seconds = time.perf_counter() - t0
        nodata = ds.nodata
        profile = {"crs": str(ds.crs), "transform": tuple(ds.transform),
                   "resolution": ds.res, "nodata": nodata,
                   "raster_size": [ds.width, ds.height],
                   "county_bbox_pixels": [int(bounds_window.width), int(bounds_window.height)]}

    total_direct, total_tiled = int(direct.sum()), int(tiled.sum())
    equal = np.array_equal(direct, tiled)
    print(json.dumps({"metadata": profile,
                      "direct_valid_pixels": total_direct,
                      "window_valid_pixels": total_tiled,
                      "histograms_equal": bool(equal),
                      "direct_seconds": direct_seconds,
                      "window_seconds": window_seconds,
                      "tile_size": tile_size}, indent=2))
    if not equal:
        raise AssertionError(f"Histogram mismatch: {np.flatnonzero(direct != tiled).tolist()}")

    classes = np.flatnonzero((direct != 0) | (tiled != 0))
    csv_path = output_dir / "results.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["class_value", "direct_pixel_count",
            "window_pixel_count", "difference_window_minus_direct",
            "direct_percent_of_valid", "window_percent_of_valid"])
        writer.writeheader()
        for code in classes:
            writer.writerow({"class_value": int(code),
                "direct_pixel_count": int(direct[code]),
                "window_pixel_count": int(tiled[code]),
                "difference_window_minus_direct": int(tiled[code]-direct[code]),
                "direct_percent_of_valid": f"{100*direct[code]/total_direct:.8f}" if total_direct else "",
                "window_percent_of_valid": f"{100*tiled[code]/total_tiled:.8f}" if total_tiled else ""})
    if not equal:
        raise AssertionError("Output comparison failed")


def main():
    data_dir = Path(os.environ.get("AGENT_DATA_DIR", "Data"))
    workspace = Path(os.environ.get("AGENT_WORKSPACE", "."))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raster", type=Path, default=data_dir / "landcover_pa.tif")
    parser.add_argument("--counties", type=Path, default=data_dir / "counties.geojson")
    parser.add_argument("--output-dir", type=Path, default=workspace)
    parser.add_argument("--tile-size", type=int, default=512)
    args = parser.parse_args()
    run(args.raster, args.counties, args.output_dir, args.tile_size)

if __name__ == "__main__":
    main()
''')
print(p)