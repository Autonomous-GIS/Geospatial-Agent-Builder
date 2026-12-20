import os
w=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Prepare Centre County elevation and land-cover rasters on one analysis grid.

The land-cover raster defines the target CRS, resolution, and pixel lattice.
Elevation is warped with bilinear resampling; categorical land cover uses nearest
neighbor. Both products are restricted to Centre County and share an exact grid.

Usage:
  python align_study_rasters.py [--data-dir INPUT] [--output-dir OUTPUT]
"""
from __future__ import annotations
import argparse
import json
import math
from pathlib import Path

import numpy as np
import rasterio
from rasterio.features import geometry_mask
from rasterio.transform import array_bounds
from rasterio.windows import Window, transform as window_transform
from rasterio.warp import Resampling, reproject
import geopandas as gpd


def centre_county(path: Path):
    counties = gpd.read_file(path)
    if counties.crs is None:
        raise ValueError(f"County boundaries have no CRS: {path}")
    if 'NAME' not in counties.columns:
        raise ValueError("County file must have a NAME column")
    match = counties[counties['NAME'].astype(str).str.casefold() == 'centre']
    if 'STATEFP' in counties.columns:
        match = match[match['STATEFP'].astype(str).str.zfill(2) == '42']
    elif 'GEOID' in counties.columns:
        match = match[match['GEOID'].astype(str).str.zfill(5) == '42027']
    if len(match) != 1:
        raise ValueError(f"Expected exactly one Centre County, PA feature; found {len(match)}")
    geom = match.geometry.iloc[0]
    if geom is None or geom.is_empty or not geom.is_valid:
        raise ValueError("Centre County geometry is empty or invalid")
    return geom, counties.crs, str(match.iloc[0].get('GEOID', '42027'))


def make_outputs(data_dir: Path, output_dir: Path):
    elevation_path = data_dir / 'elevation_pa.tif'
    landcover_path = data_dir / 'landcover_pa.tif'
    counties_path = data_dir / 'counties.geojson'
    for p in (elevation_path, landcover_path, counties_path):
        if not p.exists():
            raise FileNotFoundError(p)
    output_dir.mkdir(parents=True, exist_ok=True)
    elev_out = output_dir / 'centre_elevation_aligned.tif'
    land_out = output_dir / 'centre_landcover_aligned.tif'
    checks_out = output_dir / 'grid_checks.json'
    county_geom, county_crs, county_geoid = centre_county(counties_path)

    with rasterio.open(landcover_path) as lc, rasterio.open(elevation_path) as dem:
        if lc.count < 1 or dem.count < 1:
            raise ValueError('Input raster has no bands')
        if lc.crs is None or dem.crs is None:
            raise ValueError('Input rasters must have defined CRS')
        target_crs = lc.crs
        county_target = gpd.GeoSeries([county_geom], crs=county_crs).to_crs(target_crs).iloc[0]
        # Snap the county's bounding window to the land-cover pixel lattice, so
        # its origin remains aligned with the source grid (not an arbitrary bbox).
        a, b, c, d, e, f = lc.transform[:6]
        if b != 0 or d != 0 or a <= 0 or e >= 0:
            raise ValueError('Expected north-up, non-rotated land-cover grid')
        minx, miny, maxx, maxy = county_target.bounds
        col0 = math.floor((minx - c) / a)
        col1 = math.ceil((maxx - c) / a)
        row0 = math.floor((maxy - f) / e)  # e is negative
        row1 = math.ceil((miny - f) / e)
        # The county extent is expected to be within the Pennsylvania source.
        col0, row0 = max(0, col0), max(0, row0)
        col1, row1 = min(lc.width, col1), min(lc.height, row1)
        if col1 <= col0 or row1 <= row0:
            raise ValueError('Centre County does not overlap the land-cover raster')
        width, height = col1 - col0, row1 - row0
        win = Window(col0, row0, width, height)
        dst_transform = window_transform(win, lc.transform)
        county_inside = geometry_mask([county_target.__geo_interface__],
                                      out_shape=(height, width), transform=dst_transform,
                                      all_touched=False, invert=True)
        if not county_inside.any():
            raise ValueError('No target pixel centers fall inside Centre County')

        lc_nodata = lc.nodata if lc.nodata is not None else 0
        dem_nodata = dem.nodata if dem.nodata is not None else -9999.0
        land = np.full((height, width), lc_nodata, dtype=np.dtype(lc.dtypes[0]))
        elev = np.full((height, width), dem_nodata, dtype=np.float32)
        reproject(source=rasterio.band(lc, 1), destination=land,
                  src_transform=lc.transform, src_crs=lc.crs, src_nodata=lc.nodata,
                  dst_transform=dst_transform, dst_crs=target_crs, dst_nodata=lc_nodata,
                  resampling=Resampling.nearest, init_dest_nodata=True)
        reproject(source=rasterio.band(dem, 1), destination=elev,
                  src_transform=dem.transform, src_crs=dem.crs, src_nodata=dem.nodata,
                  dst_transform=dst_transform, dst_crs=target_crs, dst_nodata=dem_nodata,
                  resampling=Resampling.bilinear, init_dest_nodata=True,
                  num_threads=2)
        # Apply identical county mask to both layers. Any source nodata inside
        # the county remains nodata as well.
        land[~county_inside] = lc_nodata
        elev[~county_inside] = dem_nodata
        land_valid = county_inside & (land != lc_nodata)
        elev_valid = county_inside & np.isfinite(elev) & (elev != dem_nodata)
        profile_base = dict(driver='GTiff', width=width, height=height, count=1,
                            crs=target_crs, transform=dst_transform,
                            tiled=True, compress='deflate', zlevel=6,
                            BIGTIFF='IF_SAFER')
        with rasterio.open(land_out, 'w', **profile_base, dtype=land.dtype,
                           nodata=lc_nodata, predictor=2) as dst:
            dst.write(land, 1)
            dst.set_band_description(1, 'Land cover (nearest-neighbor; source classes preserved)')
            dst.update_tags(AREA_OR_POINT='Area', study_area='Centre County, Pennsylvania',
                            resampling='nearest', source=landcover_path.name)
            factors=[2,4,8,16]
            factors=[x for x in factors if width//x >= 1 and height//x >= 1]
            if factors: dst.build_overviews(factors, Resampling.nearest)
        with rasterio.open(elev_out, 'w', **profile_base, dtype='float32',
                           nodata=dem_nodata, predictor=3) as dst:
            dst.write(elev, 1)
            dst.set_band_description(1, 'Elevation (bilinear resampling)')
            dst.update_tags(AREA_OR_POINT='Area', study_area='Centre County, Pennsylvania',
                            resampling='bilinear', source=elevation_path.name,
                            units=dem.units[0] if dem.units else 'source units')
            if factors: dst.build_overviews(factors, Resampling.average)

    # Reopen products and independently verify exact grid compatibility.
    with rasterio.open(elev_out) as ed, rasterio.open(land_out) as ld:
        ea, la = ed.read(1, masked=True), ld.read(1, masked=True)
        common = (~np.ma.getmaskarray(ea)) & (~np.ma.getmaskarray(la))
        checks = {
            'study_area': 'Centre County, Pennsylvania', 'county_geoid': county_geoid,
            'target_grid_source': landcover_path.name,
            'target_crs': ld.crs.to_string(), 'width': ld.width, 'height': ld.height,
            'transform': list(ld.transform)[:6],
            'bounds': list(ld.bounds), 'resolution': [ld.transform.a, abs(ld.transform.e)],
            'pixel_alignment': {
                'same_crs': ed.crs == ld.crs,
                'same_width_height': [ed.width, ed.height] == [ld.width, ld.height],
                'same_transform': ed.transform == ld.transform,
            },
            'county_mask_pixels': int(county_inside.sum()),
            'county_bbox_pixels': int(county_inside.size),
            'elevation': {'dtype': ed.dtypes[0], 'nodata': ed.nodata,
                          'valid_pixels': int((~np.ma.getmaskarray(ea)).sum()),
                          'valid_min': float(ea.min()) if ea.count() else None,
                          'valid_max': float(ea.max()) if ea.count() else None,
                          'resampling': 'bilinear'},
            'landcover': {'dtype': ld.dtypes[0], 'nodata': ld.nodata,
                          'valid_pixels': int((~np.ma.getmaskarray(la)).sum()),
                          'classes_present': [int(v) for v in np.unique(la.compressed())],
                          'resampling': 'nearest'},
            'joint_valid_pixels': int(common.sum()),
            'joint_valid_fraction_of_county_pixels': float(common.sum()/county_inside.sum()),
        }
        checks['compatible'] = all(checks['pixel_alignment'].values()) and common.any()
        if not checks['compatible']:
            raise RuntimeError('Output grid compatibility/overlap validation failed')
    checks_out.write_text(json.dumps(checks, indent=2) + '\n', encoding='utf-8')
    return elev_out, land_out, checks_out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-dir', type=Path, default=Path(__file__).resolve().parent.parent / 'input',
                        help='Directory containing the three source files')
    parser.add_argument('--output-dir', type=Path, default=Path(__file__).resolve().parent,
                        help='Directory for aligned rasters and grid_checks.json')
    args = parser.parse_args()
    paths = make_outputs(args.data_dir, args.output_dir)
    for p in paths: print(p)

if __name__ == '__main__':
    main()
'''
open(os.path.join(w,'align_study_rasters.py'),'w').write(script)
print('wrote script',len(script))