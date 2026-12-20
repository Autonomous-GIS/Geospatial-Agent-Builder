#!/usr/bin/env python3
"""Compute census-tract developed-land share using memory-bounded raster windows.

The default developed classes (NLCD 21--24) represent developed open space through
high-intensity developed land. Share is calculated as developed valid pixel area / all
valid land-cover pixel area inside each tract. Raster pixels are assigned by their
center (rasterize all_touched=False). Nodata is excluded using the raster's validity
mask; the input raster's zero nodata values therefore do not enter the denominator.

Example:
    python developed_area.py landcover_az.tif tracts_az.gpkg \\
        maricopa_developed.gpkg validation.csv
"""
from __future__ import annotations

import argparse
import csv
import math
import os
from pathlib import Path
from typing import Iterable

import fiona
import numpy as np
import rasterio
from pyproj import CRS as PyprojCRS
from rasterio.features import rasterize
from rasterio.warp import transform_geom
from shapely.geometry import shape, box


def calculate_developed_share(
    raster_path: str | os.PathLike,
    tracts_path: str | os.PathLike,
    output_gpkg: str | os.PathLike,
    validation_csv: str | os.PathLike,
    *,
    input_layer: str | None = None,
    output_layer: str = "tracts",
    state_fips: str = "04",
    county_fips: str = "013",
    developed_classes: Iterable[int] = (21, 22, 23, 24),
    window_size: int = 512,
) -> dict:
    """Write Maricopa tract developed-area results and per-tract QC CSV.

    Processing is tile-based, not whole-raster-based. The dominant temporary arrays
    are one source tile, one byte mask, a developed mask, and an int32 tract-label
    tile; even if window_size exceeds source block dimensions, the arrays are bounded
    by window_size squared. Inputs are opened read-only.

    Returns a short run summary. Input vectors are filtered using STATEFP/COUNTYFP.
    Areas are in square metres, derived from the raster pixel area and CRS units.
    """
    if window_size < 1 or window_size > 2048:
        raise ValueError("window_size must be between 1 and 2048 pixels to keep memory bounded")
    developed_classes = tuple(int(x) for x in developed_classes)
    out_gpkg, out_csv = Path(output_gpkg), Path(validation_csv)
    out_gpkg.parent.mkdir(parents=True, exist_ok=True)
    out_csv.parent.mkdir(parents=True, exist_ok=True)

    # Read only the target county's features and transform them to the raster grid CRS.
    with fiona.open(tracts_path, layer=input_layer) as src_vec:
        source_crs = src_vec.crs_wkt or src_vec.crs
        source_schema = src_vec.schema.copy()
        selected = []
        for feat in src_vec:
            props = feat["properties"]
            if str(props.get("STATEFP", "")) != state_fips or str(props.get("COUNTYFP", "")) != county_fips:
                continue
            geom_src = feat["geometry"]
            if not geom_src:
                continue
            selected.append((dict(props), geom_src))
        vec_crs = source_crs

    if not selected:
        raise ValueError(f"No tracts found for STATEFP={state_fips}, COUNTYFP={county_fips}")

    with rasterio.open(raster_path) as raster:
        if raster.count < 1:
            raise ValueError("Raster contains no bands")
        raster_crs = raster.crs
        transformed = []
        for props, geom in selected:
            g = transform_geom(vec_crs, raster_crs, geom, precision=-1)
            sg = shape(g)
            if sg.is_empty:
                continue
            transformed.append((props, geom, g, sg.bounds))
        selected = transformed
        n = len(selected)
        if not n:
            raise ValueError("No non-empty transformed tract geometries")

        # Determine pixel ground area in m². Affine determinant handles rotated grids.
        determinant = abs(raster.transform.a * raster.transform.e - raster.transform.b * raster.transform.d)
        if raster.crs is None or not raster.crs.is_projected:
            raise ValueError("Raster CRS must be projected to calculate square-metre areas")
        axes = PyprojCRS.from_user_input(raster.crs).axis_info
        factors = [a.unit_conversion_factor for a in axes[:2]]
        if len(factors) < 2 or any(f is None for f in factors):
            raise ValueError("Could not determine projected CRS linear units")
        pixel_area_m2 = determinant * factors[0] * factors[1]
        if not math.isfinite(pixel_area_m2) or pixel_area_m2 <= 0:
            raise ValueError("Invalid raster pixel area")

        valid_counts = np.zeros(n, dtype=np.int64)
        developed_counts = np.zeros(n, dtype=np.int64)
        # Explicit bounded tiles; 512 is aligned to this input's native tile layout.
        for row_off in range(0, raster.height, window_size):
            for col_off in range(0, raster.width, window_size):
              win = rasterio.windows.Window(
                  col_off, row_off,
                  min(window_size, raster.width - col_off),
                  min(window_size, raster.height - row_off),
              )
              arr = raster.read(1, window=win)
              valid = raster.read_masks(1, window=win) > 0
              if not valid.any():
                  continue
              bounds = rasterio.windows.bounds(win, raster.transform)
              tile_box = box(*bounds)
              # A bbox prefilter avoids rasterizing every county geometry in every tile.
              shapes = []
              ids = []
              for i, (_, _, geom, gbounds) in enumerate(selected):
                  if tile_box.intersects(box(*gbounds)):
                      shapes.append((geom, i + 1))
                      ids.append(i + 1)
              if not shapes:
                  continue
              labels = rasterize(
                  shapes,
                  out_shape=arr.shape,
                  transform=rasterio.windows.transform(win, raster.transform),
                  fill=0,
                  all_touched=False,
                  dtype="int32",
              )
              in_tract = valid & (labels > 0)
              if not in_tract.any():
                  continue
              valid_counts += np.bincount(labels[in_tract], minlength=n + 1)[1:n + 1]
              developed = in_tract & np.isin(arr, developed_classes)
              if developed.any():
                  developed_counts += np.bincount(labels[developed], minlength=n + 1)[1:n + 1]
    # Construct output and checks from the exact same integer pixel tallies.
    rows = []
    for i, (props, geom_src, _geom_raster, _bounds) in enumerate(selected):
        den = int(valid_counts[i])
        num = int(developed_counts[i])
        share = float(num / den) if den else None
        valid_area = den * pixel_area_m2
        developed_area = num * pixel_area_m2
        rows.append({
            "properties": props,
            "geometry": geom_src,
            "valid_pixels": den,
            "developed_pixels": num,
            "valid_area_m2": valid_area,
            "developed_area_m2": developed_area,
            "share": share,
        })

    schema = source_schema.copy()
    schema["properties"] = dict(schema["properties"])
    schema["properties"].update({
        "VALID_PIX": "int",
        "DEV_PIX": "int",
        "VALID_M2": "float",
        "DEV_M2": "float",
        "DEV_SHARE": "float",
    })
    # Use the source CRS in the output; geometries are preserved unmodified.
    gpkg_crs = source_crs
    if out_gpkg.exists():
        out_gpkg.unlink()
    with fiona.open(
        out_gpkg, "w", driver="GPKG", layer=output_layer,
        schema=schema, crs=gpkg_crs,
    ) as dst:
        for row in rows:
            p = dict(row["properties"])
            p.update({
                "VALID_PIX": row["valid_pixels"],
                "DEV_PIX": row["developed_pixels"],
                "VALID_M2": row["valid_area_m2"],
                "DEV_M2": row["developed_area_m2"],
                "DEV_SHARE": row["share"],
            })
            dst.write({"geometry": row["geometry"], "properties": p})

    # One QC row per tract, making output and numerical invariants auditable.
    with out_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "GEOID", "valid_landcover_pixels", "developed_pixels",
            "valid_land_area_m2", "developed_area_m2", "developed_share",
            "share_in_0_1", "developed_le_valid", "area_identity_ok",
        ])
        writer.writeheader()
        for row in rows:
            den, num = row["valid_pixels"], row["developed_pixels"]
            share = row["share"]
            writer.writerow({
                "GEOID": row["properties"].get("GEOID", ""),
                "valid_landcover_pixels": den,
                "developed_pixels": num,
                "valid_land_area_m2": f'{row["valid_area_m2"]:.3f}',
                "developed_area_m2": f'{row["developed_area_m2"]:.3f}',
                "developed_share": "" if share is None else f"{share:.10f}",
                "share_in_0_1": "" if share is None else str(0.0 <= share <= 1.0).lower(),
                "developed_le_valid": str(num <= den).lower(),
                "area_identity_ok": str(abs(row["developed_area_m2"] - num * pixel_area_m2) < 1e-6).lower(),
            })

    return {
        "tract_count": len(rows),
        "tracts_with_valid_pixels": int(sum(r["valid_pixels"] > 0 for r in rows)),
        "total_valid_pixels": int(valid_counts.sum()),
        "total_developed_pixels": int(developed_counts.sum()),
        "pixel_area_m2": pixel_area_m2,
        "output_gpkg": str(out_gpkg),
        "validation_csv": str(out_csv),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raster", help="single-band land-cover raster")
    parser.add_argument("tracts", help="tract GeoPackage with STATEFP/COUNTYFP fields")
    parser.add_argument("output_gpkg")
    parser.add_argument("validation_csv")
    parser.add_argument("--input-layer")
    parser.add_argument("--window-size", type=int, default=512,
                        help="documented upper bound for processing tile dimensions (default 512)")
    args = parser.parse_args()
    print(calculate_developed_share(
        args.raster, args.tracts, args.output_gpkg, args.validation_csv,
        input_layer=args.input_layer, window_size=args.window_size,
    ))


if __name__ == "__main__":
    main()
