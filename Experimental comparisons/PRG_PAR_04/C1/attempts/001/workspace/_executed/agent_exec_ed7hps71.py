import os, textwrap
w=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Compare nearest and bilinear resampling of PA elevation over Centre County.

Uses a shared, globally 100-m-snapped grid in NAD83 / UTM zone 18N (EPSG:26918).
Coverage counts target-cell centers inside the county; statistics use only those
county cells with valid resampled elevations. Source data are read-only.
"""
from pathlib import Path
import csv, json, math, os
import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.features import rasterize
from rasterio.transform import from_origin
from rasterio.warp import reproject
from pyproj import Transformer
from shapely.geometry import shape, mapping
from shapely.ops import transform as geom_transform

DATA = Path(os.environ.get("AGENT_DATA_DIR", "../input"))
WORK = Path(os.environ.get("AGENT_WORKSPACE", "."))
SRC = DATA / "elevation_pa.tif"
COUNTIES = DATA / "counties.geojson"
OUT = WORK / "results.csv"
TARGET_CRS = "EPSG:26918"  # NAD83 / UTM zone 18N; metres
PIXEL_M = 100.0
DST_NODATA = -9999.0


def find_centre_geometry():
    with COUNTIES.open(encoding="utf-8") as f:
        collection = json.load(f)
    feature = next(
        x for x in collection["features"]
        if x.get("properties", {}).get("GEOID") == "42027"
        or (x.get("properties", {}).get("STATEFP") == "42"
            and x.get("properties", {}).get("NAME", "").casefold() == "centre")
    )
    source_crs = collection.get("crs", {}).get("properties", {}).get("name", "EPSG:4269")
    geom = shape(feature["geometry"])
    if source_crs != TARGET_CRS:
        transformer = Transformer.from_crs(source_crs, TARGET_CRS, always_xy=True)
        geom = geom_transform(transformer.transform, geom)
    if geom.is_empty or not geom.is_valid:
        raise ValueError("Centre County geometry is empty or invalid")
    return geom


def make_grid(geom):
    # Snap outer extent to globally anchored 100-m pixel boundaries.
    minx, miny, maxx, maxy = geom.bounds
    left = math.floor(minx / PIXEL_M) * PIXEL_M
    bottom = math.floor(miny / PIXEL_M) * PIXEL_M
    right = math.ceil(maxx / PIXEL_M) * PIXEL_M
    top = math.ceil(maxy / PIXEL_M) * PIXEL_M
    width = int(round((right - left) / PIXEL_M))
    height = int(round((top - bottom) / PIXEL_M))
    return from_origin(left, top, PIXEL_M, PIXEL_M), width, height


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    county = find_centre_geometry()
    dst_transform, width, height = make_grid(county)
    county_mask = rasterize(
        [(mapping(county), 1)], out_shape=(height, width),
        transform=dst_transform, fill=0, all_touched=False, dtype="uint8"
    ).astype(bool)
    county_cells = int(county_mask.sum())
    if county_cells == 0:
        raise ValueError("No target cell centers fall inside county")

    rows = []
    methods = [("nearest", Resampling.nearest), ("bilinear", Resampling.bilinear)]
    with rasterio.open(SRC) as src:
        if src.crs is None:
            raise ValueError("Elevation raster has no CRS")
        for name, method in methods:
            dest = np.full((height, width), DST_NODATA, dtype=np.float32)
            reproject(
                source=rasterio.band(src, 1), destination=dest,
                src_transform=src.transform, src_crs=src.crs,
                src_nodata=src.nodata, dst_transform=dst_transform,
                dst_crs=TARGET_CRS, dst_nodata=DST_NODATA,
                resampling=method, init_dest_nodata=True,
            )
            values = dest[county_mask & np.isfinite(dest) & (dest != DST_NODATA)].astype(np.float64)
            n = int(values.size)
            if not n:
                raise ValueError(f"No valid data after {name} resampling")
            rows.append({
                "method": name,
                "target_crs": TARGET_CRS,
                "pixel_size_m": int(PIXEL_M),
                "county_grid_cells": county_cells,
                "valid_cells": n,
                "coverage_pct": 100.0 * n / county_cells,
                "valid_area_km2_nominal": n * PIXEL_M * PIXEL_M / 1_000_000,
                "elevation_units": "source units (metadata unspecified)",
                "minimum": float(np.min(values)),
                "mean": float(np.mean(values)),
                "median": float(np.median(values)),
                "maximum": float(np.max(values)),
                "stddev_population": float(np.std(values, ddof=0)),
            })

    fields = list(rows[0].keys())
    with OUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    for row in rows:
        print(row)
    print(f"Wrote {OUT}")

if __name__ == "__main__":
    main()
'''
open(w+'/analysis.py','w').write(script)
print(w+'/analysis.py')