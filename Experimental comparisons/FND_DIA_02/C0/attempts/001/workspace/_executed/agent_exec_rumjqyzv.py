import os,csv, numpy as np, rasterio, json
from pathlib import Path
from shapely.geometry import shape
from rasterio.warp import transform_geom,reproject,Resampling
from rasterio.windows import from_bounds,Window
from rasterio.features import geometry_mask
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE']); W.mkdir(parents=True,exist_ok=True)
features=json.load(open(D/'counties.geojson'))['features']
feature=next(f for f in features if f['properties'].get('NAME')=='Travis' and f['properties'].get('STATEFP')=='48')
with rasterio.open(D/'landcover_tx.tif') as lc, rasterio.open(D/'elevation_tx.tif') as elev:
 geom=transform_geom('OGC:CRS84',lc.crs,feature['geometry']); g=shape(geom)
 window=from_bounds(*g.bounds,transform=lc.transform).round_offsets().round_lengths().intersection(Window(0,0,lc.width,lc.height))
 land=lc.read(1,window=window); transform=lc.window_transform(window)
 county=geometry_mask([geom],out_shape=land.shape,transform=transform,invert=True,all_touched=False)
 elevation=np.full(land.shape,np.nan,dtype='float32')
 reproject(rasterio.band(elev,1),elevation,src_transform=elev.transform,src_crs=elev.crs,src_nodata=elev.nodata,dst_transform=transform,dst_crs=lc.crs,dst_nodata=np.nan,resampling=Resampling.bilinear,init_dest_nodata=True)
 nodata=lc.nodata
 valid=county & (land!=nodata) & np.isfinite(elevation)
 developed_codes=[21,22,23,24]
 masks={'Developed':valid & np.isin(land,developed_codes),'Other land cover':valid & ~np.isin(land,developed_codes)}
 rows=[]
 for label,mask in masks.items():
  v=elevation[mask].astype('float64')
  rows.append({'land_cover_group':label,'mean_elevation_raster_units':f'{v.mean():.6f}','median_elevation_raster_units':f'{np.median(v):.6f}','std_dev_elevation_raster_units':f'{v.std():.6f}','pixel_count':int(v.size),'area_km2':f'{v.size*900/1e6:.6f}'})
 out=W/'elevation_by_cover.csv'
 with out.open('w',newline='') as f:
  writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
 diff=elevation[masks['Developed']].mean()-elevation[masks['Other land cover']].mean()
 audit=f'''# Elevation by land-cover group — analysis audit

## Result
Within the rasterized Travis County boundary, mean elevation is **{rows[0]['mean_elevation_raster_units']}** for developed pixels and **{rows[1]['mean_elevation_raster_units']}** for other valid land-cover pixels, a developed-minus-other difference of **{diff:.6f} raster units** (developed lower). The rasters do not declare a measurement unit in their metadata; the values are reported as raster units, not asserted as a verified physical unit.

## Inputs and selection
- `elevation_tx.tif`: single-band float32 elevation raster, EPSG:4269, 1-arc-second grid, NoData = -9999.
- `landcover_tx.tif`: single-band uint8 land-cover raster, EPSG:5070, 30 m grid, NoData = 0.
- `counties.geojson`: selected feature with `STATEFP=48` and `NAME=Travis` (GEOID 48453; geometry is CRS84).
- Developed = standard NLCD developed class codes 21, 22, 23, and 24 (open space through high intensity). Other = every non-NoData land-cover code except those developed codes. The classification is based on the supplied code values; the raster itself has no descriptive class metadata.

## Method
1. Reprojected the selected county geometry from CRS84 into the land-cover raster CRS. A land-cover pixel was included if its center falls within the county polygon (`all_touched=False`).
2. Used the 30 m land-cover grid as the analysis grid. Reprojected elevation to this grid by bilinear interpolation (sampling to land-cover pixel centers); excluded elevation NoData and land-cover NoData pixels.
3. Calculated the unweighted arithmetic mean, median, and population standard deviation across included pixels. Both groups use the same equal-area EPSG:5070 grid, so equal pixel weighting is appropriate. Area is pixel count × 900 m².

## Results file
`elevation_by_cover.csv` contains per-group summary statistics, valid pixel counts, and represented area. Counts: {rows[0]['pixel_count']:,} developed pixels and {rows[1]['pixel_count']:,} other-cover pixels. Total analyzed: {sum(r['pixel_count'] for r in rows):,} pixels ({sum(int(r['pixel_count']) for r in rows)*900/1e6:.3f} km²).

## Interpretation and caveats
The mean for developed land is lower in this raster-based comparison; this is a descriptive association, not evidence that development caused elevation differences. The result depends on the developed-code definition, the land-cover grid and year (not specified in raster metadata), pixel-center boundary rule, and bilinear elevation resampling. Elevation metadata do not identify vertical units or datum, so the numeric comparison is valid in the raster's common units; physical units should be confirmed from source documentation before labeling values as meters or feet. Boundary pixels are assigned by their centers and the county outline's coordinate precision.
'''
(W/'analysis_audit.md').write_text(audit)
print(out, out.stat().st_size, 'difference',diff, 'audit', (W/'analysis_audit.md').stat().st_size)
print(out.read_text())
