#!/usr/bin/env python3
"""Clip Centre County, PA elevation and land-cover rasters to one exact grid.

The land-cover raster defines the target CRS, 30 m (or source-native) resolution,
grid origin, and pixel phase. Outputs cover the county's bounding window within
the land-cover source, with cells outside the county set to each product's
NoData value. Elevation is bilinearly resampled; categorical land cover uses
nearest-neighbour. This aligns grids; it does not correct source georeferencing
or establish feature-level co-registration.
"""
from __future__ import annotations
import argparse
import json
import math
from pathlib import Path

import fiona
import numpy as np
import rasterio
from affine import Affine
from rasterio.features import geometry_mask
from rasterio.enums import Resampling
from rasterio.warp import reproject, transform_geom


def get_county_geometry(vector_path: Path, county_name: str, statefp: str, target_crs):
    with fiona.open(vector_path) as src:
        if not src.crs and not src.crs_wkt:
            raise ValueError(f"County boundary has no CRS: {vector_path}")
        matches = [feat for feat in src
                   if str(feat["properties"].get("NAME", "")).casefold() == county_name.casefold()
                   and str(feat["properties"].get("STATEFP", "")) == str(statefp)]
        if len(matches) != 1:
            raise ValueError(f"Expected one {county_name} county in state {statefp}; found {len(matches)}")
        geom = matches[0]["geometry"]
        if geom is None:
            raise ValueError("Selected county feature has no geometry")
        return transform_geom(src.crs_wkt or src.crs, target_crs, geom, precision=-1)


def county_window(geom, transform, width, height):
    """Return integer window covering geometry bounds, clipped to source grid."""
    if not (transform.a > 0 and transform.e < 0 and
            abs(transform.b) < 1e-12 and abs(transform.d) < 1e-12):
        raise ValueError("This utility expects a north-up, unrotated land-cover grid")
    left, bottom, right, top = _geometry_bounds(geom)
    col0 = math.floor((left - transform.c) / transform.a)
    col1 = math.ceil((right - transform.c) / transform.a)
    row0 = math.floor((transform.f - top) / -transform.e)
    row1 = math.ceil((transform.f - bottom) / -transform.e)
    col0, row0 = max(0, col0), max(0, row0)
    col1, row1 = min(width, col1), min(height, row1)
    if col1 <= col0 or row1 <= row0:
        raise ValueError("County geometry does not intersect land-cover raster extent")
    return col0, row0, col1, row1


def _geometry_bounds(geom):
    # Bounds over all coordinates, supporting Polygon and MultiPolygon.
    coords = []
    def walk(obj):
        if isinstance(obj, (list, tuple)):
            if len(obj) >= 2 and isinstance(obj[0], (int, float)) and isinstance(obj[1], (int, float)):
                coords.append((obj[0], obj[1]))
            else:
                for part in obj:
                    walk(part)
    walk(geom["coordinates"])
    if not coords:
        raise ValueError("County geometry contains no coordinates")
    xs, ys = zip(*coords)
    return min(xs), min(ys), max(xs), max(ys)


def profile_for(src, *, crs, transform, width, height, dtype, nodata):
    profile = src.profile.copy()
    profile.update(driver="GTiff", crs=crs, transform=transform, width=width,
                   height=height, count=1, dtype=np.dtype(dtype).name, nodata=nodata,
                   compress="deflate", predictor=3 if np.issubdtype(np.dtype(dtype), np.floating) else 2,
                   tiled=True, BIGTIFF="IF_SAFER")
    for key in ("photometric", "interleave", "blockxsize", "blockysize"):
        profile.pop(key, None)
    return profile


def run(elevation_path: Path, landcover_path: Path, counties_path: Path, out_dir: Path,
        county_name="Centre", statefp="42"):
    out_dir.mkdir(parents=True, exist_ok=True)
    elevation_out = out_dir / "centre_elevation_aligned.tif"
    landcover_out = out_dir / "centre_landcover_aligned.tif"
    checks_out = out_dir / "grid_checks.json"

    with rasterio.open(landcover_path) as lc, rasterio.open(elevation_path) as elev:
        if lc.crs is None or elev.crs is None:
            raise ValueError("Both input rasters must have defined CRS metadata")
        if lc.count < 1 or elev.count < 1:
            raise ValueError("Input raster contains no bands")
        target_crs = lc.crs
        geom = get_county_geometry(counties_path, county_name, statefp, target_crs)
        col0, row0, col1, row1 = county_window(geom, lc.transform, lc.width, lc.height)
        width, height = col1-col0, row1-row0
        target_transform = lc.transform * Affine.translation(col0, row0)

        # Read only the Centre County land-cover window; nearest-neighbour is
        # implicit because this raster already defines the target grid.
        landcover = lc.read(1, window=((row0, row1), (col0, col1)))
        inside = geometry_mask([geom], out_shape=(height, width), transform=target_transform,
                               all_touched=False, invert=True)
        lc_nodata = lc.nodata
        if lc_nodata is None:
            lc_nodata = 0
        if np.issubdtype(landcover.dtype, np.integer):
            numeric_nodata = float(lc_nodata)
            limits = np.iinfo(landcover.dtype)
            if not numeric_nodata.is_integer() or not (limits.min <= numeric_nodata <= limits.max):
                raise ValueError("Land-cover NoData is not representable in source dtype")
            lc_nodata = int(numeric_nodata)
        landcover = landcover.copy()
        landcover[~inside] = lc_nodata
        lc_profile = profile_for(lc, crs=target_crs, transform=target_transform,
                                 width=width, height=height, dtype=landcover.dtype, nodata=lc_nodata)
        with rasterio.open(landcover_out, "w", **lc_profile) as dst:
            dst.write(landcover, 1)
            dst.set_band_description(1, "Land cover (nearest; native target grid)")

        # Reproject directly from the source onto the final grid. Passing a
        # Rasterio band avoids loading the full Pennsylvania raster in memory.
        elev_nodata = elev.nodata if elev.nodata is not None else -9999.0
        dst_dtype = np.dtype("float32")
        destination = np.full((height, width), elev_nodata, dtype=dst_dtype)
        reproject(source=rasterio.band(elev, 1), destination=destination,
                  src_transform=elev.transform, src_crs=elev.crs, src_nodata=elev.nodata,
                  dst_transform=target_transform, dst_crs=target_crs, dst_nodata=elev_nodata,
                  resampling=Resampling.bilinear, init_dest_nodata=True, num_threads=2)
        destination[~inside] = elev_nodata
        elev_profile = profile_for(elev, crs=target_crs, transform=target_transform,
                                   width=width, height=height, dtype=dst_dtype, nodata=elev_nodata)
        with rasterio.open(elevation_out, "w", **elev_profile) as dst:
            dst.write(destination, 1)
            dst.set_band_description(1, "Elevation (bilinear resampling)")

        source_info = {
            "elevation": {"path": str(elevation_path), "crs": str(elev.crs), "transform": list(elev.transform),
                          "width": elev.width, "height": elev.height, "dtype": elev.dtypes[0], "nodata": elev.nodata},
            "landcover": {"path": str(landcover_path), "crs": str(lc.crs), "transform": list(lc.transform),
                          "width": lc.width, "height": lc.height, "dtype": lc.dtypes[0], "nodata": lc.nodata},
        }

    # Re-open written products and verify exact grid identity and useful data.
    with rasterio.open(elevation_out) as e, rasterio.open(landcover_out) as l:
        same_crs = e.crs == l.crs
        same_transform = e.transform == l.transform
        same_shape = (e.width, e.height) == (l.width, l.height)
        elevation_valid = int(np.count_nonzero(e.dataset_mask()))
        landcover_valid = int(np.count_nonzero(l.dataset_mask()))
        checks = {
            "study_area": f"{county_name} County, Pennsylvania",
            "source_inputs": source_info,
            "target_grid": {"crs": str(l.crs), "transform": list(l.transform),
                            "width": l.width, "height": l.height,
                            "bounds": list(l.bounds), "pixel_size": [l.transform.a, abs(l.transform.e)],
                            "grid_reference": "landcover_pa.tif native grid; county bounding window"},
            "processing": {"county_mask": "pixel-center inclusion (all_touched=False)",
                           "elevation_resampling": "bilinear", "landcover_resampling": "nearest (native grid)",
                           "elevation_nodata": e.nodata, "landcover_nodata": l.nodata},
            "validation": {"both_outputs_open": True, "same_crs": same_crs,
                           "same_transform": same_transform, "same_width_height": same_shape,
                           "exact_grid_match": bool(same_crs and same_transform and same_shape),
                           "elevation_valid_pixel_count": elevation_valid,
                           "landcover_valid_pixel_count": landcover_valid,
                           "both_have_valid_pixels": bool(elevation_valid > 0 and landcover_valid > 0)}
        }
        if not checks["validation"]["exact_grid_match"]:
            raise RuntimeError("Output rasters failed exact grid equality checks")
        if not checks["validation"]["both_have_valid_pixels"]:
            raise RuntimeError("One or both outputs contain no valid pixels")
    checks_out.write_text(json.dumps(checks, indent=2) + "\n", encoding="utf-8")
    return elevation_out, landcover_out, checks_out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--elevation", type=Path, required=True, help="Input elevation raster")
    p.add_argument("--landcover", type=Path, required=True, help="Input categorical land-cover raster; defines target grid")
    p.add_argument("--counties", type=Path, required=True, help="County boundary vector with NAME and STATEFP fields")
    p.add_argument("--out-dir", type=Path, default=Path("."), help="Output directory (default: current directory)")
    p.add_argument("--county-name", default="Centre")
    p.add_argument("--statefp", default="42", help="State FIPS code (Pennsylvania=42)")
    args = p.parse_args()
    outputs = run(args.elevation, args.landcover, args.counties, args.out_dir, args.county_name, args.statefp)
    for path in outputs:
        print(path)

if __name__ == "__main__":
    main()
