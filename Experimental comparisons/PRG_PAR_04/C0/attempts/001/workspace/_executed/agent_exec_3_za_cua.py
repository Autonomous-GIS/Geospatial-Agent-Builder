import os, textwrap
w=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Compare nearest and bilinear resampling of the PA elevation raster for Centre County.

Grid policy: EPSG:26918 (UTM 18N), 100 m square cells aligned to integer
multiples of 100 m, with extent covering the county bounds. County membership is
by cell center. Resampling is performed directly from the source raster; source
nodata is honored. Statistics use only county-center cells with valid resampled
values. Elevation units are not specified in the source metadata, so values are
reported in source units (the data appear to be elevation in metres).
"""
import os, json, csv, math
import numpy as np
import rasterio
from rasterio.warp import reproject, Resampling, transform_geom
from rasterio.features import geometry_mask
from rasterio.transform import Affine

DATA = os.environ.get("AGENT_DATA_DIR", "../input")
OUT = os.environ.get("AGENT_WORKSPACE", ".")
DEM_PATH = os.path.join(DATA, "elevation_pa.tif")
COUNTIES_PATH = os.path.join(DATA, "counties.geojson")
CSV_PATH = os.path.join(OUT, "results.csv")
TARGET_CRS = "EPSG:26918"
CELL = 100.0

def main():
    with open(COUNTIES_PATH, encoding="utf-8") as f:
        fc = json.load(f)
    feats = [ft for ft in fc["features"] if ft.get("properties", {}).get("NAME") == "Centre"
             and ft.get("properties", {}).get("STATEFP") == "42"]
    if len(feats) != 1:
        raise ValueError(f"Expected one Centre County, PA feature, found {len(feats)}")
    geom = transform_geom(fc.get("crs", {}).get("properties", {}).get("name", "EPSG:4326"),
                          TARGET_CRS, feats[0]["geometry"], precision=8)
    xcoords = [p[0] for ring in geom["coordinates"] for p in ring]
    ycoords = [p[1] for ring in geom["coordinates"] for p in ring]
    xmin = math.floor(min(xcoords) / CELL) * CELL
    xmax = math.ceil(max(xcoords) / CELL) * CELL
    ymin = math.floor(min(ycoords) / CELL) * CELL
    ymax = math.ceil(max(ycoords) / CELL) * CELL
    width, height = int(round((xmax-xmin)/CELL)), int(round((ymax-ymin)/CELL))
    dst_transform = Affine(CELL, 0, xmin, 0, -CELL, ymax)
    county = geometry_mask([geom], out_shape=(height, width), transform=dst_transform,
                           invert=True, all_touched=False)
    county_n = int(county.sum())
    if county_n == 0:
        raise ValueError("No target cell centers fall inside county geometry")

    results = []
    with rasterio.open(DEM_PATH) as src:
        nodata = src.nodata
        for method, how in (("nearest", Resampling.nearest), ("bilinear", Resampling.bilinear)):
            dst = np.full((height, width), np.nan, dtype="float32")
            reproject(source=rasterio.band(src, 1), destination=dst,
                      src_transform=src.transform, src_crs=src.crs, src_nodata=nodata,
                      dst_transform=dst_transform, dst_crs=TARGET_CRS,
                      dst_nodata=np.nan, resampling=how, init_dest_nodata=True,
                      num_threads=2)
            valid = county & np.isfinite(dst)
            vals = dst[valid].astype("float64")
            n = int(vals.size)
            stats = {
                "valid_cells": n,
                "coverage_pct": (100.0*n/county_n),
                "valid_area_km2": n * CELL * CELL / 1e6,
                "elevation_min": float(np.min(vals)) if n else "",
                "elevation_max": float(np.max(vals)) if n else "",
                "elevation_mean": float(np.mean(vals)) if n else "",
                "elevation_median": float(np.median(vals)) if n else "",
                "elevation_std_pop": float(np.std(vals, ddof=0)) if n else "",
            }
            results.append({
                "method": method, "target_crs": TARGET_CRS, "cell_size_m": CELL,
                "grid_width": width, "grid_height": height,
                "county_center_cells": county_n,
                "county_area_km2_center_estimate": county_n*CELL*CELL/1e6,
                "source_nodata": nodata,
                "elevation_units": "source units (metadata unspecified)", **stats
            })
    fields = list(results[0].keys())
    os.makedirs(OUT, exist_ok=True)
    with open(CSV_PATH, "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=fields)
        wr.writeheader(); wr.writerows(results)
    print(f"Wrote {CSV_PATH}; target grid {width} x {height}, county-center cells {county_n}")
    for r in results:
        print(r["method"], "valid", r["valid_cells"], "coverage%", round(r["coverage_pct"], 5),
              "min/mean/median/max", *(round(r[k], 3) for k in ("elevation_min", "elevation_mean", "elevation_median", "elevation_max")))

if __name__ == "__main__":
    main()
'''
open(os.path.join(w,'analysis.py'),'w').write(script)
print('script written')