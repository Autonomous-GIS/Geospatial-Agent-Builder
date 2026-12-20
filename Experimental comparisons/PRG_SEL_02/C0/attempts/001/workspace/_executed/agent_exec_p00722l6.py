from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'developed_area.py'
script='''#!/usr/bin/env python3
"""Calculate developed-land share in census tracts from a categorical raster.

Share = developed, valid raster cells / all valid raster cells whose CENTERS
fall in the tract. The raster must use a projected CRS; cell areas are converted
to square metres. Processing is tiled so memory use is bounded independently of
tract size (default tile size 1024 x 1024 pixels).

For NLCD-style rasters, the conventional developed classes are 21, 22, 23, 24.
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path
from typing import Iterable

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.errors import WindowError
from rasterio.features import geometry_window, rasterize
from rasterio.windows import Window


def _select_county(tracts: gpd.GeoDataFrame, county_geoid: str) -> gpd.GeoDataFrame:
    """Select a county using a 5-digit state+county FIPS GEOID."""
    county_geoid = str(county_geoid).zfill(5)
    if len(county_geoid) != 5 or not county_geoid.isdigit():
        raise ValueError("county_geoid must be a five-digit state+county FIPS code")
    if {'STATEFP', 'COUNTYFP'}.issubset(tracts.columns):
        keep = (tracts['STATEFP'].astype(str).str.zfill(2) == county_geoid[:2]) & \
               (tracts['COUNTYFP'].astype(str).str.zfill(3) == county_geoid[2:])
    elif 'GEOID' in tracts.columns:
        keep = tracts['GEOID'].astype(str).str.startswith(county_geoid)
    else:
        raise ValueError("tracts need STATEFP/COUNTYFP or GEOID fields")
    result = tracts.loc[keep].copy()
    if result.empty:
        raise ValueError(f"No census tracts found for county {county_geoid}")
    return result


def calculate_developed_share(
    raster_path: str | Path,
    tracts_path: str | Path,
    *,
    county_geoid: str = "04013",
    developed_classes: Iterable[int] = (21, 22, 23, 24),
    layer: str | None = None,
    tile_size: int = 1024,
    all_touched: bool = False,
) -> gpd.GeoDataFrame:
    """Return county tract geometries with developed area and share attributes.

    Valid denominator cells exclude the raster's nodata value and any cells
    masked by the raster. `all_touched=False` uses the usual pixel-center rule;
    set True if boundary-touching pixels should instead be included. Results are
    area-weighted by the raster pixel area (all cells in a regular grid have the
    same area). No full-raster array is read into memory.
    """
    if tile_size < 1:
        raise ValueError("tile_size must be a positive integer")
    classes = np.asarray(tuple(developed_classes))
    if classes.size == 0:
        raise ValueError("developed_classes cannot be empty")

    tracts = gpd.read_file(tracts_path, layer=layer) if layer else gpd.read_file(tracts_path)
    if tracts.crs is None:
        raise ValueError("tract layer has no CRS")
    tracts = _select_county(tracts, county_geoid)
    if tracts.geometry.isna().any() or tracts.geometry.is_empty.any():
        raise ValueError("tract layer contains empty or missing geometry")
    if (~tracts.geometry.is_valid).any():
        raise ValueError("tract layer contains invalid geometry; repair it before analysis")

    with rasterio.open(raster_path) as src:
        if src.crs is None or not src.crs.is_projected:
            raise ValueError("raster must have a projected CRS for area calculations")
        try:
            unit_factor = float(src.crs.linear_units_factor[1])
        except Exception as exc:
            raise ValueError("could not determine raster CRS linear units") from exc
        # Affine determinant accommodates rotated/sheared grids, not just north-up.
        pixel_area_m2 = abs(src.transform.a * src.transform.e - src.transform.b * src.transform.d) * unit_factor**2
        if not math.isfinite(pixel_area_m2) or pixel_area_m2 <= 0:
            raise ValueError("raster has invalid pixel area")

        projected = tracts.to_crs(src.crs)
        valid_counts, developed_counts = [], []
        for geom in projected.geometry:
            try:
                bounds_win = geometry_window(src, [geom.__geo_interface__], pad_x=0, pad_y=0)
            except WindowError:
                valid_counts.append(0)
                developed_counts.append(0)
                continue
            # Clip geometry window to raster bounds. Offsets/dimensions are integral.
            c0 = max(0, int(bounds_win.col_off)); r0 = max(0, int(bounds_win.row_off))
            c1 = min(src.width, int(bounds_win.col_off + bounds_win.width))
            r1 = min(src.height, int(bounds_win.row_off + bounds_win.height))
            valid_n = developed_n = 0
            for row in range(r0, r1, tile_size):
                h = min(tile_size, r1 - row)
                for col in range(c0, c1, tile_size):
                    w = min(tile_size, c1 - col)
                    win = Window(col, row, w, h)
                    inside = rasterize(
                        [(geom.__geo_interface__, 1)], out_shape=(h, w),
                        transform=src.window_transform(win), fill=0,
                        all_touched=all_touched, dtype="uint8",
                    ).astype(bool, copy=False)
                    values = src.read(1, window=win)
                    valid = inside & (src.read_masks(1, window=win) != 0)
                    if src.nodata is not None:
                        valid &= values != src.nodata
                    valid_n += int(np.count_nonzero(valid))
                    developed_n += int(np.count_nonzero(valid & np.isin(values, classes)))
            valid_counts.append(valid_n)
            developed_counts.append(developed_n)

        tracts['valid_pixel_count'] = np.asarray(valid_counts, dtype=np.int64)
        tracts['developed_pixel_count'] = np.asarray(developed_counts, dtype=np.int64)
        tracts['valid_area_m2'] = tracts['valid_pixel_count'] * pixel_area_m2
        tracts['developed_area_m2'] = tracts['developed_pixel_count'] * pixel_area_m2
        tracts['developed_share'] = np.divide(
            tracts['developed_pixel_count'], tracts['valid_pixel_count'],
            out=np.full(len(tracts), np.nan, dtype=float), where=tracts['valid_pixel_count'].to_numpy() > 0,
        )
    return tracts


def write_validation_csv(result: gpd.GeoDataFrame, path: str | Path) -> None:
    """Write transparent per-tract metrics and arithmetic/range validation."""
    counts_ok = result['developed_pixel_count'] <= result['valid_pixel_count']
    shares = result['developed_share']
    share_ok = shares.isna() | ((shares >= 0) & (shares <= 1))
    area_ok = np.isclose(
        result['developed_area_m2'].to_numpy(),
        result['developed_pixel_count'].to_numpy() * (result['valid_area_m2'].to_numpy() /
            result['valid_pixel_count'].replace(0, np.nan).to_numpy()),
        rtol=1e-12, atol=1e-8, equal_nan=True,
    )
    status = np.where(counts_ok & share_ok & area_ok, 'PASS', 'FAIL')
    report = pd.DataFrame({
        'GEOID': result['GEOID'].astype(str) if 'GEOID' in result else result.index.astype(str),
        'county_geoid': result['STATEFP'].astype(str).str.zfill(2) + result['COUNTYFP'].astype(str).str.zfill(3)
            if {'STATEFP','COUNTYFP'}.issubset(result.columns) else '',
        'valid_pixel_count': result['valid_pixel_count'].to_numpy(),
        'developed_pixel_count': result['developed_pixel_count'].to_numpy(),
        'valid_area_m2': result['valid_area_m2'].to_numpy(),
        'developed_area_m2': result['developed_area_m2'].to_numpy(),
        'developed_share': shares.to_numpy(),
        'count_check': np.where(counts_ok, 'PASS', 'FAIL'),
        'share_range_check': np.where(share_ok, 'PASS', 'FAIL'),
        'area_arithmetic_check': np.where(area_ok, 'PASS', 'FAIL'),
        'validation_status': status,
    })
    report.to_csv(path, index=False, float_format='%.12g')


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('raster', help='categorical land-cover raster')
    parser.add_argument('tracts', help='census tract vector file')
    parser.add_argument('output_gpkg', help='output GeoPackage path')
    parser.add_argument('--validation-csv', help='optional per-tract validation CSV')
    parser.add_argument('--county-geoid', default='04013', help='5-digit county FIPS, default Maricopa County (04013)')
    parser.add_argument('--layer', help='input tract layer name')
    parser.add_argument('--tile-size', type=int, default=1024, help='processing tile size in pixels (default 1024)')
    parser.add_argument('--all-touched', action='store_true', help='include every pixel touched by each tract')
    args = parser.parse_args()
    result = calculate_developed_share(
        args.raster, args.tracts, county_geoid=args.county_geoid, layer=args.layer,
        tile_size=args.tile_size, all_touched=args.all_touched,
    )
    result.to_file(args.output_gpkg, layer='developed_share', driver='GPKG', index=False)
    if args.validation_csv:
        write_validation_csv(result, args.validation_csv)


if __name__ == '__main__':
    main()
'''
p.write_text(script)
print(p, p.stat().st_size)
