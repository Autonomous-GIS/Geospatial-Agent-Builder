#!/usr/bin/env python3
"""Estimate developed-land slope shares for King County using supplied rasters.

Run with AGENT_DATA_DIR and AGENT_WORKSPACE set. Requires rasterio, numpy,
shapely, pyproj. Output is conditional on land-cover/terrain valid overlap.
"""
import os, json, math, csv
from pathlib import Path
import numpy as np
import rasterio
from rasterio.warp import transform_geom, reproject, Resampling
from rasterio.windows import from_bounds
from rasterio.features import rasterize
from shapely.geometry import shape, mapping
from pyproj import Transformer

DATA = Path(os.environ['AGENT_DATA_DIR'])
OUT = Path(os.environ['AGENT_WORKSPACE']); OUT.mkdir(parents=True, exist_ok=True)
LC_PATH=DATA/'landcover_wa.tif'; DEM_PATH=DATA/'elevation_wa.tif'
COUNTY_PATH=DATA/'counties.geojson'; COUNTY_ID='53033'
DEVELOPED={21,22,23,24}; THRESHOLDS=(15.0,30.0); CELL_AREA_M2=900.0

with open(COUNTY_PATH) as f: fc=json.load(f)
feature=next(ft for ft in fc['features'] if ft['properties'].get('GEOID')==COUNTY_ID)
county_src_crs=fc.get('crs',{}).get('properties',{}).get('name','OGC:CRS84')
county_geom=shape(feature['geometry'])

with rasterio.open(LC_PATH) as lc:
    lc_crs=lc.crs; lc_res=lc.res
    geom_lc=json.loads(json.dumps(transform_geom(county_src_crs, lc_crs, mapping(county_geom))))
    # Align crop precisely with the supplied land-cover grid, including 2-cell edge margin.
    b=shape(geom_lc).bounds
    win=from_bounds(*b, transform=lc.transform)
    c0=max(0, math.floor(win.col_off)-2); r0=max(0, math.floor(win.row_off)-2)
    c1=min(lc.width, math.ceil(win.col_off+win.width)+2)
    r1=min(lc.height, math.ceil(win.row_off+win.height)+2)
    window=rasterio.windows.Window(c0,r0,c1-c0,r1-r0)
    land=lc.read(1,window=window)
    dst_transform=lc.window_transform(window)
    dst_crs=lc_crs
    lc_nodata=lc.nodata
    county_mask=rasterize([(geom_lc,1)],out_shape=land.shape,transform=dst_transform,
                          fill=0,all_touched=False,dtype='uint8').astype(bool)
    lc_valid=county_mask & (land != lc_nodata if lc_nodata is not None else np.ones(land.shape,bool))
    dev=lc_valid & np.isin(land,list(DEVELOPED))
    pixel_m=float(abs(lc_res[0]))
    # Assert square 30m projected cells as supplied.
    if not np.isclose(abs(lc_res[0]),abs(lc_res[1]),rtol=0,atol=1e-8):
        raise ValueError('Expected square land-cover cells for this implementation')

# Warp continuous elevation to the exact land-cover grid. Invalid elevations remain NoData.
dem=np.full(land.shape,np.nan,dtype='float32')
with rasterio.open(DEM_PATH) as src:
    reproject(source=rasterio.band(src,1), destination=dem,
              src_transform=src.transform,src_crs=src.crs,src_nodata=src.nodata,
              dst_transform=dst_transform,dst_crs=dst_crs,dst_nodata=np.nan,
              resampling=Resampling.bilinear,init_dest_nodata=True)

# Horn 3x3 derivative: only interior cells with all nine elevation samples valid.
valid=np.isfinite(dem)
if dem.shape[0] < 3 or dem.shape[1] < 3: raise ValueError('Crop too small for slope')
z=dem
center=valid[1:-1,1:-1].copy()
for dr in (-1,0,1):
    for dc in (-1,0,1): center &= valid[1+dr:dem.shape[0]-1+dr,1+dc:dem.shape[1]-1+dc]
# Array-row orientation reverses northing, but slope magnitude is unaffected.
dzdx=((z[:-2,2:]+2*z[1:-1,2:]+z[2:,2:])-(z[:-2,:-2]+2*z[1:-1,:-2]+z[2:,:-2]))/(8*pixel_m)
dzdy=((z[2:,:-2]+2*z[2:,1:-1]+z[2:,2:])-(z[:-2,:-2]+2*z[:-2,1:-1]+z[:-2,2:]))/(8*pixel_m)
slope=np.full(dem.shape,np.nan,dtype='float32')
slope[1:-1,1:-1]=np.degrees(np.arctan(np.hypot(dzdx,dzdy)))
slope_valid=np.zeros(dem.shape,bool); slope_valid[1:-1,1:-1]=center
usable=dev & slope_valid
n_dev=int(dev.sum()); n_usable=int(usable.sum())
if not n_usable: raise RuntimeError('No developed cells with valid terrain support')
if not n_dev: raise RuntimeError('No developed land-cover cells in county')
coverage=n_usable/n_dev
lc_n=int(lc_valid.sum()); county_n=int(county_mask.sum())
terrain_county_n=int((slope_valid & county_mask).sum())
rows=[]
for t in THRESHOLDS:
    numerator=int((usable & (slope>=t)).sum())
    rows.append({
      'county':'King County, Washington','geoid':COUNTY_ID,
      'slope_threshold_deg':f'{t:g}','threshold_rule':'slope >= threshold',
      'developed_classes':'21;22;23;24','developed_cells_landcover_valid':n_dev,
      'developed_cells_terrain_usable':n_usable,'developed_terrain_coverage_pct':100*coverage,
      'developed_cells_at_or_above_threshold':numerator,
      'developed_area_usable_km2':n_usable*CELL_AREA_M2/1e6,
      'developed_area_at_or_above_threshold_km2':numerator*CELL_AREA_M2/1e6,
      'share_usable_developed_pct':100*numerator/n_usable,
      'county_cells_center_in_boundary':county_n,'county_landcover_valid_cells':lc_n,
      'county_landcover_coverage_pct':100*lc_n/county_n,
      'county_cells_with_valid_terrain':terrain_county_n,
      'county_terrain_coverage_pct':100*terrain_county_n/county_n,
      'method':'30m EPSG:5070 grid; bilinear DEM warp; Horn 3x3 slope; center-in county mask; common valid developed-cell denominator'
    })

outpath=OUT/'results.csv'
with open(outpath,'w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
# Summary diagnostics for inspectability and checks.
valid_slopes=slope[slope_valid & county_mask]
summary={
 'elevation_resampled_min':float(np.nanmin(dem)), 'elevation_resampled_max':float(np.nanmax(dem)),
 'county_valid_slope_min_deg':float(np.nanmin(valid_slopes)),
 'county_valid_slope_median_deg':float(np.nanmedian(valid_slopes)),
 'county_valid_slope_p95_deg':float(np.nanpercentile(valid_slopes,95)),
 'county_valid_slope_max_deg':float(np.nanmax(valid_slopes)),
 'county_landcover_valid_cells':lc_n,'county_cells':county_n,
 'developed_landcover_valid_cells':n_dev,'developed_terrain_usable_cells':n_usable,
 'developed_terrain_coverage_pct':100*coverage,
 'developed_county_share_of_usable_terrain_pct':100*n_usable/lc_n,
 'slope_valid_county_cells':terrain_county_n,
 'input_landcover_crs':str(lc_crs),'landcover_resolution_m':list(lc_res),
 'input_elevation_crs':'EPSG:4269','assumed_elevation_vertical_unit':'meters (not encoded in raster metadata)',
 'slope_thresholds_deg':list(THRESHOLDS)
}
(OUT/'diagnostics.json').write_text(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2)); print('Wrote',outpath)
