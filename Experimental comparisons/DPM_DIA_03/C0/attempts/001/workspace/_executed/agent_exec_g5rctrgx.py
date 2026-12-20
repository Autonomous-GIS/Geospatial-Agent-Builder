import os, textwrap
ws=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Assess and summarize Centre County elevation/land-cover compatibility.

Reads source rasters and counties.geojson without modifying them. Writes
results.csv and decision_note.md to --output-dir (default AGENT_WORKSPACE).
Requires rasterio, numpy, shapely, pyproj.
"""
import argparse, csv, json, os
from pathlib import Path
import numpy as np
import rasterio
from rasterio.features import geometry_mask, geometry_window
from rasterio.warp import transform_geom, reproject, Resampling
from rasterio.windows import transform as window_transform
from shapely.geometry import shape, box


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--input-dir', default=os.environ.get('AGENT_DATA_DIR', ''))
    p.add_argument('--output-dir', default=os.environ.get('AGENT_WORKSPACE', '.'))
    args = p.parse_args()
    srcdir, outdir = Path(args.input_dir), Path(args.output_dir)
    outdir.mkdir(parents=True, exist_ok=True)
    ep, lp, cp = srcdir/'elevation_pa.tif', srcdir/'landcover_pa.tif', srcdir/'counties.geojson'
    with cp.open() as f:
        counties = json.load(f)
    feature = next(x for x in counties['features'] if x['properties'].get('GEOID') == '42027')
    # The supplied GeoJSON declares CRS84 (lon/lat); use that declaration explicitly.
    county = shape(feature['geometry'])
    county_crs = 'EPSG:4326'
    rows = []
    def add(metric, value, units='', detail=''):
        rows.append({'metric': metric, 'value': value, 'units': units, 'detail': detail})
    with rasterio.open(ep) as elev, rasterio.open(lp) as lc:
        add('elevation_crs', elev.crs.to_string())
        add('elevation_dimensions', f'{elev.width} x {elev.height}', 'pixels')
        add('elevation_resolution', ' x '.join(f'{v:.12g}' for v in elev.res), 'CRS units (degrees)')
        add('elevation_dtype_nodata', f'{elev.dtypes[0]} / {elev.nodata}')
        add('elevation_vertical_units', elev.units[0] or 'not encoded', detail='Confirm vertical units/datum before physical interpretation.')
        add('landcover_crs', lc.crs.to_string())
        add('landcover_dimensions', f'{lc.width} x {lc.height}', 'pixels')
        add('landcover_resolution', ' x '.join(f'{v:g}' for v in lc.res), 'meters')
        add('landcover_dtype_nodata', f'{lc.dtypes[0]} / {lc.nodata}')
        add('same_crs_and_grid', 'no', detail='Different CRS, units, resolution, dimensions, and affine transforms; no direct cell-by-cell overlay.')
        g_lc = shape(transform_geom(county_crs, lc.crs, feature['geometry']))
        county_area_km2 = g_lc.area / 1e6
        coverage = g_lc.intersection(box(*lc.bounds)).area / g_lc.area
        win = geometry_window(lc, [g_lc.__geo_interface__])
        land = lc.read(1, window=win)
        aff = window_transform(win, lc.transform)
        inside = geometry_mask([g_lc.__geo_interface__], out_shape=land.shape, transform=aff, invert=True)
        land_valid = inside & (land != lc.nodata)
        aligned_elev = np.full(land.shape, elev.nodata if elev.nodata is not None else np.nan, dtype='float32')
        reproject(source=rasterio.band(elev, 1), destination=aligned_elev,
                  src_transform=elev.transform, src_crs=elev.crs, src_nodata=elev.nodata,
                  dst_transform=aff, dst_crs=lc.crs, dst_nodata=elev.nodata,
                  resampling=Resampling.bilinear, init_dest_nodata=True)
        elev_valid = inside & np.isfinite(aligned_elev)
        if elev.nodata is not None:
            elev_valid &= aligned_elev != elev.nodata
        joint = land_valid & elev_valid
        vals = aligned_elev[joint]
        add('county', feature['properties']['NAME'] + ', Pennsylvania', detail='GEOID ' + feature['properties']['GEOID'])
        add('county_area', f'{county_area_km2:.3f}', 'km2', 'Area measured in EPSG:5070.')
        add('landcover_footprint_coverage', f'{coverage:.8f}', 'fraction of county area')
        add('county_landcover_valid_cells', int(land_valid.sum()), '30 m target cells')
        add('county_elevation_valid_cells_after_bilinear_warp', int(elev_valid.sum()), '30 m target cells')
        add('joint_valid_cells', int(joint.sum()), '30 m target cells')
        add('joint_valid_fraction_of_county_cells', f'{joint.sum()/inside.sum():.8f}', 'fraction')
        add('aligned_elevation_mean', f'{float(vals.mean()):.3f}', 'source vertical units; metadata unspecified')
        for q, v in zip((0, 25, 50, 75, 100), np.percentile(vals, (0,25,50,75,100))):
            add(f'aligned_elevation_percentile_{q}', f'{v:.3f}', 'source vertical units; metadata unspecified')
        for code, n in zip(*np.unique(land[land_valid], return_counts=True)):
            add(f'landcover_class_{int(code)}_cells', int(n), 'cells', 'Category code retained; nearest-neighbor is required for resampling.')
        add('target_grid_recommendation', 'EPSG:5070; land-cover 30 m grid', detail='Use the land-cover affine transform as the common grid; clip to Centre County.')
        add('resampling_recommendation', 'elevation: bilinear; land cover: nearest neighbor', detail='Continuous versus categorical data.')
    with (outdir/'results.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['metric','value','units','detail'])
        writer.writeheader(); writer.writerows(rows)
    note = f'''# Joint raster analysis: Centre County, Pennsylvania

**Decision:** The rasters overlap geographically but cannot be combined directly cell by cell. Elevation is a 20,990 × 10,067 float32 raster in geographic NAD83 (EPSG:4269), at 1-arc-second spacing in degrees, with -9999 nodata. Land cover is a 20,480 × 14,336 uint8 raster in projected EPSG:5070, at 30 m, with 0 nodata. Their CRSs, units, pixel sizes, grids, and data types differ. A matching row/column index does not represent the same ground location.

**Recommended setup:** Use the land-cover grid in EPSG:5070 as the common 30 m grid, and crop/mask to the Centre County boundary (GEOID 42027). Reproject elevation onto that grid with bilinear interpolation; reproject land cover only if needed, using nearest-neighbor to preserve category codes. Keep each layer's nodata mask and calculate statistics only where both are valid. EPSG:5070 is an equal-area CRS appropriate to county-scale area/class summaries and avoids resampling the categorical raster unnecessarily. A local projected grid could also work, but is not needed for this setup.

The county footprint is covered by the land-cover raster, and the check found {{joint}} cells valid in both layers on the recommended grid ({{fraction:.2%}} of in-county target cells). Elevation metadata does not specify vertical units, so verify its units/datum before interpreting values as physical elevations. `results.csv` gives metadata, coverage, aligned elevation summary, and land-cover class counts. Run `analysis.py` to reproduce the outputs; source inputs remain read-only.
'''.format(joint=int(joint.sum()), fraction=float(joint.sum()/inside.sum()))
    (outdir/'decision_note.md').write_text(note)

if __name__ == '__main__':
    main()
'''
open(os.path.join(ws,'analysis.py'),'w').write(script)
print('wrote',os.path.join(ws,'analysis.py'))