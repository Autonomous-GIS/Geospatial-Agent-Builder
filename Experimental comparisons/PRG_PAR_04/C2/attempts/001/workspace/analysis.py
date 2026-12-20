#!/usr/bin/env python3
"""Compare nearest and bilinear elevation warps on a shared Centre County 100 m grid.

Inputs are read-only files in AGENT_DATA_DIR. Writes results.csv and
 decision_note.md in AGENT_WORKSPACE. Statistics use center-in-county cells;
 elevation units are the source raster's units (not declared in its metadata).
"""
from __future__ import annotations
import csv, json, math, os
from pathlib import Path
import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.features import geometry_mask
from rasterio.warp import reproject
from pyproj import Transformer
from shapely.geometry import shape, mapping
from shapely.ops import transform as transform_geometry

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
SOURCE = DATA / "elevation_pa.tif"
COUNTIES = DATA / "counties.geojson"
TARGET_CRS = "EPSG:26918"  # NAD83 / UTM zone 18N
PIXEL = 100.0
NODATA = -9999.0


def main():
    counties = json.loads(COUNTIES.read_text())
    matches = [f for f in counties["features"] if f.get("properties", {}).get("GEOID") == "42027"]
    if len(matches) != 1:
        raise ValueError(f"Expected one Centre County GEOID 42027 feature; got {len(matches)}")
    source_crs = counties.get("crs", {}).get("properties", {}).get("name", "OGC:CRS84")
    geom_src = shape(matches[0]["geometry"])
    county = transform_geometry(Transformer.from_crs(source_crs, TARGET_CRS, always_xy=True).transform, geom_src)
    minx, miny, maxx, maxy = county.bounds
    # Global 100 m alignment; snapped outward to fully contain county extent.
    left = math.floor(minx / PIXEL) * PIXEL
    bottom = math.floor(miny / PIXEL) * PIXEL
    right = math.ceil(maxx / PIXEL) * PIXEL
    top = math.ceil(maxy / PIXEL) * PIXEL
    width, height = int(round((right-left)/PIXEL)), int(round((top-bottom)/PIXEL))
    transform = rasterio.Affine(PIXEL, 0, left, 0, -PIXEL, top)
    in_county = geometry_mask([mapping(county)], out_shape=(height, width), transform=transform,
                              invert=True, all_touched=False)
    county_cells = int(in_county.sum())
    if not county_cells:
        raise RuntimeError("No target cell centers fell inside Centre County")

    values = {}
    with rasterio.open(SOURCE) as src:
        if src.count != 1 or src.crs is None:
            raise ValueError("Expected a single-band georeferenced source raster")
        src_nodata = src.nodatavals[0]
        if src_nodata is None:
            raise ValueError("Source nodata is undeclared; refusing to infer a sentinel")
        # One direct warp per method from the original; no chained resampling.
        for label, method in (("nearest", Resampling.nearest), ("bilinear", Resampling.bilinear)):
            arr = np.full((height, width), NODATA, dtype=np.float32)
            reproject(source=rasterio.band(src, 1), destination=arr,
                      src_transform=src.transform, src_crs=src.crs, src_nodata=src_nodata,
                      dst_transform=transform, dst_crs=TARGET_CRS, dst_nodata=NODATA,
                      resampling=method, init_dest_nodata=True)
            valid = in_county & np.isfinite(arr) & (arr != NODATA)
            if not valid.any():
                raise RuntimeError(f"No valid output cells for {label}")
            values[label] = (arr, valid)
        source_meta = {"source_crs": src.crs.to_string(), "source_shape": [src.height, src.width],
                       "source_dtype": src.dtypes[0], "source_nodata": src_nodata,
                       "source_units": src.units[0], "source_mask_flags": [str(x) for x in src.mask_flag_enums[0]],
                       "source_transform": list(src.transform)[:6]}

    common = values["nearest"][1] & values["bilinear"][1]
    if common.sum() == 0:
        raise RuntimeError("Nearest/bilinear outputs have no common valid county cells")
    delta = values["bilinear"][0][common].astype(np.float64) - values["nearest"][0][common].astype(np.float64)
    paired = {"paired_valid_cells": int(common.sum()), "bilinear_minus_nearest_mean": float(delta.mean()),
              "bilinear_minus_nearest_mae": float(np.abs(delta).mean()),
              "bilinear_minus_nearest_rmse": float(np.sqrt(np.mean(delta**2))),
              "bilinear_minus_nearest_max_abs": float(np.abs(delta).max())}

    rows = []
    for label in ("nearest", "bilinear"):
        arr, valid = values[label]
        v = arr[valid].astype(np.float64)
        rows.append({
            "method": label, "target_crs": TARGET_CRS, "cell_size_m": PIXEL,
            "grid_origin_x_m": left, "grid_origin_y_top_m": top,
            "width": width, "height": height, "county_center_cells": county_cells,
            "valid_cells": int(valid.sum()), "coverage_pct": 100.0 * valid.sum() / county_cells,
            "elevation_units": source_meta["source_units"] or "unspecified (source metadata)",
            "mean": float(v.mean()), "std_population": float(v.std()),
            "min": float(v.min()), "p05": float(np.percentile(v, 5)),
            "median": float(np.median(v)), "p95": float(np.percentile(v, 95)), "max": float(v.max()),
            **paired,
        })
    with (OUT / "results.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)

    # Tiny controlled test on a 2x2 plane: nearest samples source; bilinear at
    # the center averages the four values. Both methods must yield known values.
    test_src = np.array([[0., 10.], [20., 30.]], dtype="float32")
    test_dst_n = np.full((1,1), -9999., dtype="float32")
    test_dst_b = np.full((1,1), -9999., dtype="float32")
    # Source pixels 1x1 from (0,2) to (2,0); target center at (1,1).
    for method, dst in ((Resampling.nearest, test_dst_n), (Resampling.bilinear, test_dst_b)):
        reproject(test_src, dst, src_transform=rasterio.Affine(1,0,0,0,-1,2), src_crs="EPSG:3857",
                  dst_transform=rasterio.Affine(2,0,0,0,-2,2), dst_crs="EPSG:3857",
                  resampling=method, src_nodata=None, dst_nodata=-9999.)
    # GDAL nearest tie-breaking can select one of the central source samples;
    # all must be source values, while the centered bilinear result is 15.
    assert float(test_dst_n[0,0]) in {0., 10., 20., 30.}
    assert np.isclose(float(test_dst_b[0,0]), 15.0), test_dst_b
    assert width > 0 and height > 0 and county_cells > 0
    # Reopen generated CSV and verify reported geometry/coverage and values.
    with (OUT / "results.csv").open(newline="") as f:
        check = list(csv.DictReader(f))
    assert len(check) == 2 and all(0 <= float(r["coverage_pct"]) <= 100 for r in check)
    assert all(float(r["min"]) <= float(r["mean"]) <= float(r["max"]) for r in check)

    def fmt(x): return f"{x:,.3f}"
    note = f"""# Centre County elevation resampling comparison

## Result
Both methods were warped directly from the original elevation raster onto one common, county-covering grid: **{TARGET_CRS}**, 100 m square cells, {width} columns × {height} rows, origin-aligned to 100 m multiples. Grid bounds are easting {left:.0f}–{right:.0f} m and northing {bottom:.0f}–{top:.0f} m. The county mask includes cells whose centers fall within the supplied Centre County (GEOID 42027) polygon. There are {county_cells:,} county-center cells.

| Method | Valid cells | Coverage | Mean | SD | Min | P05 | Median | P95 | Max |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
"""
    for r in rows:
        note += (f"| {r['method']} | {r['valid_cells']:,} | {r['coverage_pct']:.4f}% | {fmt(r['mean'])} | {fmt(r['std_population'])} | {fmt(r['min'])} | {fmt(r['p05'])} | {fmt(r['median'])} | {fmt(r['p95'])} | {fmt(r['max'])} |\n")
    note += f"""\nStatistics are in **{rows[0]['elevation_units']}**; the source GeoTIFF has no declared vertical units, so values are not labeled as meters or feet. Both methods have {paired['paired_valid_cells']:,} common valid cells; on that paired footprint bilinear − nearest has mean {fmt(paired['bilinear_minus_nearest_mean'])}, MAE {fmt(paired['bilinear_minus_nearest_mae'])}, RMSE {fmt(paired['bilinear_minus_nearest_rmse'])}, and maximum absolute difference {fmt(paired['bilinear_minus_nearest_max_abs'])} in source units. For a smooth continuous terrain surface at 100 m, bilinear is the practical choice here; retain nearest when preserving a sampled source value matters. This is a use-based choice, not evidence of greater accuracy.

## Method and caveats
The input is a one-band float32 raster in EPSG:4269 with -9999 nodata and no unit metadata. Nearest preserves a source sample; bilinear interpolates a local smooth surface and can alter extrema. NoData is passed explicitly; coverage is valid output cells divided by county-center cells, not a fractional-area measure. UTM 18N and a globally 100 m-aligned grid are declared analysis choices because no exact grid origin/CRS was specified. A 100 m output grid is resampled information, not evidence of 100 m source accuracy. Acquisition date, source lineage and vertical datum are unavailable. The common transform/dimensions and CSV numerical bounds/coverage were checked, and a controlled 2×2 nearest/bilinear test passed; no output raster was retained and no independent elevation reference or accuracy assessment was available.
"""
    if len(note.split()) > 400:
        raise RuntimeError(f"decision_note.md exceeds 400 words ({len(note.split())})")
    (OUT / "decision_note.md").write_text(note)
    manifest = {"objective":"Compare nearest-neighbor and bilinear elevation resampling on a common 100 m Centre County grid.",
      "definitions":{"county":"Supplied county feature GEOID 42027","target_crs":TARGET_CRS,"pixel_size_m":PIXEL,"grid_bounds_m":[left,bottom,right,top],"dimensions":[width,height],"coverage":"valid center-in-county target cells / all center-in-county target cells","elevation_units":source_meta["source_units"] or "not declared"},
      "selected_method":"One direct warp from source for each explicit Rasterio Resampling enum; nodata passed explicitly.","inputs":[{"path":str(SOURCE),**source_meta},{"path":str(COUNTIES),"feature":"GEOID 42027"}],
      "verified_evidence":["results.csv","decision_note.md","analysis.py"],"completed_operations":["Reprojected boundary and built globally aligned UTM grid","Warped with nearest and bilinear","Masked center-in-polygon and calculated statistics/coverage","Compared paired valid cells","Ran controlled synthetic 2x2 interpolation test","Checked output CSV numerical bounds and reported coverage"] ,
      "unresolved_assumptions":["Source units, vertical datum, acquisition date and lineage unknown","Grid CRS/origin selected for task; county-center coverage is a discretized measure"],"validation_gates":{"geometry":"target bounds/dimensions explicitly built from 100 m snap; output calculations share same in-memory transform","mask":"source nodata -9999 passed to both warps; output valid footprint calculated within county mask","values":"finite non-nodata values; min <= mean <= max; synthetic method test passed","independent_accuracy":"not assessed; no reference elevation surface"},"paired_comparison":paired,"software":{"rasterio":rasterio.__version__,"gdal":rasterio.__gdal_version__,"numpy":np.__version__}}
    (OUT / "skill_task_state.json").write_text(json.dumps(manifest,indent=2))
    print(json.dumps({"grid":[width,height],"bounds":[left,bottom,right,top],"county_cells":county_cells,"rows":rows,"paired":paired,"synthetic_nearest":float(test_dst_n[0,0]),"synthetic_bilinear":float(test_dst_b[0,0]),"note_words":len(note.split()),"source_meta":source_meta},indent=2))

if __name__ == "__main__":
    main()
