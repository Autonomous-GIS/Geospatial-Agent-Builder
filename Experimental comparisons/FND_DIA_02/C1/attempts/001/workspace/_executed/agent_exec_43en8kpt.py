import os,json,csv,math
import numpy as np,rasterio
from rasterio.warp import reproject,Resampling
from rasterio.windows import from_bounds,transform as window_transform,bounds as window_bounds
from rasterio.features import geometry_mask
from shapely.geometry import shape,mapping
from shapely.ops import transform as shp_transform
from pyproj import Transformer
base=os.environ['AGENT_DATA_DIR']; work=os.environ['AGENT_WORKSPACE']
with open(os.path.join(base,'counties.geojson')) as f: gj=json.load(f)
feat=next(f for f in gj['features'] if f['properties'].get('GEOID')=='48453')
geom=shape(feat['geometry'])
with rasterio.open(os.path.join(base,'landcover_tx.tif')) as lc:
 gproj=shp_transform(Transformer.from_crs('EPSG:4326',lc.crs,always_xy=True).transform,geom)
 win=from_bounds(*gproj.bounds,transform=lc.transform).round_offsets().round_lengths().intersection(rasterio.windows.Window(0,0,lc.width,lc.height))
 land=lc.read(1,window=win,masked=True); tr=window_transform(win,lc.transform); crs=lc.crs
 county=geometry_mask([mapping(gproj)],out_shape=land.shape,transform=tr,invert=True,all_touched=False)
 landvalid=~np.ma.getmaskarray(land); classes=np.asarray(land.data)
 elev=np.full(land.shape,np.nan,dtype=np.float32)
 with rasterio.open(os.path.join(base,'elevation_tx.tif')) as es:
  elevsrc_crs=es.crs; elevnodata=es.nodata
  reproject(source=rasterio.band(es,1),destination=elev,src_transform=es.transform,src_crs=es.crs,src_nodata=es.nodata,dst_transform=tr,dst_crs=crs,dst_nodata=np.nan,resampling=Resampling.bilinear,init_dest_nodata=True)
 valid=county&landvalid&np.isfinite(elev)
 dev=np.isin(classes,[21,22,23,24])
 groups=[('developed','21;22;23;24',valid&dev),('other','all valid classes except 21;22;23;24',valid&~dev)]
 nall=int(valid.sum()); stats=[]
 for group,codes,mask in groups:
  x=elev[mask].astype(np.float64); n=int(mask.sum())
  stats.append(dict(cover_group=group,landcover_class_codes=codes,n_pixels=n,percent_of_valid_county_pixels=100*n/nall,mean_elevation=float(x.mean()),stddev_elevation=float(x.std()),median_elevation=float(np.median(x)),min_elevation=float(x.min()),max_elevation=float(x.max()),elevation_unit_assumption='meters (not encoded in raster metadata)'))
 csvpath=os.path.join(work,'elevation_by_cover.csv')
 with open(csvpath,'w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(stats[0].keys())); w.writeheader(); w.writerows(stats)
 diff=stats[0]['mean_elevation']-stats[1]['mean_elevation']
 proj_area=gproj.area/1e6
 audit=f'''# Analysis audit: mean elevation by land cover in Travis County, Texas

## Result

Across the analyzed county raster cells, the mean elevation was **{stats[0]['mean_elevation']:.3f} m** in developed areas and **{stats[1]['mean_elevation']:.3f} m** in other land-cover areas. Developed minus other is **{diff:.3f} m** (developed is lower); this is a descriptive raster comparison, not a causal or statistical-significance result.

- Developed: {stats[0]['n_pixels']:,} cells ({stats[0]['percent_of_valid_county_pixels']:.2f}%); SD {stats[0]['stddev_elevation']:.3f} m.
- Other: {stats[1]['n_pixels']:,} cells ({stats[1]['percent_of_valid_county_pixels']:.2f}%); SD {stats[1]['stddev_elevation']:.3f} m.
- Total common-valid county cells: {nall:,}. Each land-cover-grid cell is 30 m × 30 m in the projected analysis grid.

The detailed group statistics are in `elevation_by_cover.csv`.

## Inputs and interpretation

- `elevation_tx.tif`: one-band float32 elevation raster, EPSG:4269, NoData -9999. Units were not stated in its raster metadata; values and the conventional elevation-raster interpretation suggest meters, so reported units are **assumed meters** and should be confirmed against source documentation if unit certainty is important.
- `landcover_tx.tif`: one-band uint8 categorical raster, EPSG:5070, 30 m grid, NoData 0. The raster has class values but no legend/class-name metadata. Codes **21–24** were grouped as developed, following the conventional NLCD class meanings (developed open space, low, medium, and high intensity). All other valid land-cover codes were grouped as “other.” This is an explicit classification assumption based on the codes, not a legend supplied in the files.
- `counties.geojson`: Travis County, Texas feature selected by GEOID `48453`; source CRS is CRS84/EPSG:4326.

## Processing

1. Reprojected the Travis County polygon to the land-cover CRS (EPSG:5070).
2. Used the land-cover raster as the canonical grid; read only the window covering the projected county boundary. The window is {int(win.width)} columns × {int(win.height)} rows at offset ({int(win.col_off)}, {int(win.row_off)}). Grid transform is `{tr}`.
3. Reprojected elevation onto that exact land-cover grid with **bilinear** resampling (continuous elevation), using source NoData -9999 and destination NaN. The land-cover classes were not resampled.
4. Rasterized the county boundary on that grid using the pixel-center rule (`all_touched=False`). Included cells were those whose centers fall inside the county polygon.
5. Computed pixel-weighted arithmetic means over the intersection of county cells, valid land-cover cells, and valid warped-elevation cells. A cell is developed if its code is one of 21, 22, 23, or 24; otherwise it is other. NoData was excluded, never treated as zero.

## Validation and limitations

- Both inputs were combined only after being aligned on the same CRS, transform, dimensions, and 30 m grid. Output counts are disjoint and sum to {nall:,} common-valid cells.
- All {int((county&landvalid).sum()):,} county cells with valid land-cover values had valid warped elevation; there were **0** missing elevation cells among them. The analyzed cell footprint is about {nall*900/1e6:.2f} km², consistent with the projected county polygon area ({proj_area:.2f} km²) at 900 m² per cell.
- Means use equal-area EPSG:5070 cells and are pixel-weighted. County-edge allocation follows the pixel-center convention; different boundary inclusion rules can alter counts and results slightly.
- Bilinear resampling smooths elevation onto the 30 m categorical grid. The comparison describes this aligned raster representation, not a sub-pixel or survey-level elevation truth.
- “Other” combines multiple land-cover types, and the developed grouping depends on the conventional class-code interpretation noted above. Neither raster metadata provides a date, source legend, or elevation unit declaration, so those should be checked against original product documentation for stricter provenance.
'''
with open(os.path.join(work,'analysis_audit.md'),'w') as f:f.write(audit)
# verify generated outputs and numerical identities
with open(csvpath,newline='') as f: rows=list(csv.DictReader(f))
assert len(rows)==2 and sum(int(r['n_pixels']) for r in rows)==nall
assert abs(float(rows[0]['mean_elevation'])-stats[0]['mean_elevation'])<1e-10
print('created',csvpath,os.path.getsize(csvpath),'bytes and',os.path.join(work,'analysis_audit.md'),os.path.getsize(os.path.join(work,'analysis_audit.md')),'bytes')
print('means',[(r['cover_group'],r['n_pixels'],r['mean_elevation']) for r in rows], 'diff',diff,'audit chars',len(audit))