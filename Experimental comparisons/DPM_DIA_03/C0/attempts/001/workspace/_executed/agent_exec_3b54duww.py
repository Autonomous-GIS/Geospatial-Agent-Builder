import os
ws=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Assess Centre County elevation/land-cover compatibility; inputs remain read-only."""
import argparse, csv, json, os
from pathlib import Path
import numpy as np
import rasterio
from rasterio.features import geometry_mask, geometry_window
from rasterio.warp import transform_geom, reproject, Resampling
from rasterio.windows import transform as window_transform
from shapely.geometry import shape, box

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--input-dir',default=os.environ.get('AGENT_DATA_DIR',''))
    p.add_argument('--output-dir',default=os.environ.get('AGENT_WORKSPACE','.'))
    args=p.parse_args(); srcdir=Path(args.input_dir); outdir=Path(args.output_dir); outdir.mkdir(parents=True,exist_ok=True)
    with (srcdir/'counties.geojson').open() as f: counties=json.load(f)
    feature=next(x for x in counties['features'] if x['properties'].get('GEOID')=='42027')
    rows=[]
    def add(metric,value,units='',detail=''):
        rows.append({'metric':metric,'value':value,'units':units,'detail':detail})
    with rasterio.open(srcdir/'elevation_pa.tif') as elev, rasterio.open(srcdir/'landcover_pa.tif') as lc:
        add('elevation_crs',elev.crs.to_string()); add('elevation_dimensions',f'{elev.width} x {elev.height}','pixels')
        add('elevation_resolution',' x '.join(f'{v:.12g}' for v in elev.res),'CRS units (degrees)')
        add('elevation_dtype_nodata',f'{elev.dtypes[0]} / {elev.nodata}')
        add('elevation_vertical_units',elev.units[0] or 'not encoded',detail='Verify vertical units/datum before interpreting values.')
        add('landcover_crs',lc.crs.to_string()); add('landcover_dimensions',f'{lc.width} x {lc.height}','pixels')
        add('landcover_resolution',' x '.join(f'{v:g}' for v in lc.res),'meters')
        add('landcover_dtype_nodata',f'{lc.dtypes[0]} / {lc.nodata}')
        add('same_crs_and_grid','no',detail='Different CRS, units, pixel sizes and affine grids: direct pixelwise overlay is invalid.')
        # GeoJSON declares CRS84; coordinates are longitude, latitude.
        geom=shape(transform_geom('EPSG:4326',lc.crs,feature['geometry']))
        area_km2=geom.area/1e6; coverage=geom.intersection(box(*lc.bounds)).area/geom.area
        win=geometry_window(lc,[geom.__geo_interface__]); land=lc.read(1,window=win)
        affine=window_transform(win,lc.transform)
        inside=geometry_mask([geom.__geo_interface__],out_shape=land.shape,transform=affine,invert=True)
        lv=inside & (land!=lc.nodata)
        aligned=np.full(land.shape,elev.nodata if elev.nodata is not None else np.nan,dtype='float32')
        reproject(source=rasterio.band(elev,1),destination=aligned,src_transform=elev.transform,src_crs=elev.crs,
                  src_nodata=elev.nodata,dst_transform=affine,dst_crs=lc.crs,dst_nodata=elev.nodata,
                  resampling=Resampling.bilinear,init_dest_nodata=True)
        ev=inside & np.isfinite(aligned)
        if elev.nodata is not None: ev &= aligned!=elev.nodata
        joint=lv & ev; vals=aligned[joint]
        add('county','Centre, Pennsylvania',detail='GEOID 42027')
        add('county_area',f'{area_km2:.3f}','km2','Area measured in EPSG:5070.')
        add('landcover_footprint_coverage',f'{coverage:.8f}','fraction of county area')
        add('county_landcover_valid_cells',int(lv.sum()),'30 m target cells')
        add('county_elevation_valid_cells_after_bilinear_warp',int(ev.sum()),'30 m target cells')
        add('joint_valid_cells',int(joint.sum()),'30 m target cells')
        add('joint_valid_fraction_of_county_cells',f'{joint.sum()/inside.sum():.8f}','fraction')
        add('aligned_elevation_mean',f'{vals.mean():.3f}','source vertical units; metadata unspecified')
        for q,v in zip((0,25,50,75,100),np.percentile(vals,(0,25,50,75,100))):
            add(f'aligned_elevation_percentile_{q}',f'{v:.3f}','source vertical units; metadata unspecified')
        for code,n in zip(*np.unique(land[lv],return_counts=True)):
            add(f'landcover_class_{int(code)}_cells',int(n),'cells','Category code; nearest-neighbor resampling preserves classes.')
        add('target_grid_recommendation','EPSG:5070; land-cover 30 m grid',detail='Use land-cover affine transform; clip to Centre County.')
        add('resampling_recommendation','elevation: bilinear; land cover: nearest neighbor',detail='Continuous versus categorical data.')
    with (outdir/'results.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['metric','value','units','detail']); w.writeheader(); w.writerows(rows)
    note=f"""# Joint raster analysis: Centre County, Pennsylvania

**Decision:** The rasters overlap geographically but cannot be combined directly cell by cell. Elevation is a 20,990 x 10,067 float32 raster in geographic NAD83 (EPSG:4269), at 1-arc-second spacing in degrees, with -9999 nodata. Land cover is a 20,480 x 14,336 uint8 raster in projected EPSG:5070, at 30 m, with 0 nodata. Their CRSs, units, pixel sizes, grids, and data types differ; a matching row/column index does not represent the same ground location.

**Recommended setup:** Use the land-cover grid in EPSG:5070 as the common 30 m grid, and crop/mask to Centre County (GEOID 42027). Reproject elevation onto that grid with bilinear interpolation; use nearest-neighbor for land cover if it must be resampled, preserving category codes. Retain each layer's nodata mask and calculate statistics only where both are valid. EPSG:5070 is equal-area and suitable for county-scale area/class summaries, while avoiding unnecessary resampling of land cover. A local projected grid could also work but is not needed here.

The county lies within the land-cover footprint. The check found {int(joint.sum()):,} cells valid in both layers on the recommended grid ({joint.sum()/inside.sum():.2%} of in-county target cells). Elevation metadata does not specify vertical units, so verify units/datum before interpreting values as physical elevations. `results.csv` includes raster metadata, coverage, aligned elevation summary, and land-cover code counts. Run `analysis.py` to reproduce the outputs; source inputs remain read-only.
"""
    (outdir/'decision_note.md').write_text(note)
if __name__=='__main__': main()
'''
open(os.path.join(ws,'analysis.py'),'w').write(script)
print('saved',len(script))