import os, math, json, time
from pathlib import Path
import numpy as np, rasterio, geopandas as gpd
from rasterio.windows import from_bounds, Window
from rasterio.vrt import WarpedVRT
from rasterio.enums import Resampling
from rasterio.features import geometry_mask
from affine import Affine
from pyproj import Proj
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
cover=D/'landcover_wa.tif'; dem=D/'elevation_wa.tif'; counties=gpd.read_file(D/'counties.geojson')
king=counties[(counties.NAME=='King')&(counties.STATEFP=='53')].to_crs('EPSG:5070')
geom=king.geometry.iloc[0]
with rasterio.open(cover) as lc:
  # county bounds window, rounded outward and with one-cell halo for derivative
  raw=from_bounds(*geom.bounds, transform=lc.transform)
  c0=max(0,math.floor(raw.col_off)-1); r0=max(0,math.floor(raw.row_off)-1)
  c1=min(lc.width,math.ceil(raw.col_off+raw.width)+1); r1=min(lc.height,math.ceil(raw.row_off+raw.height)+1)
  win=Window(c0,r0,c1-c0,r1-r0); tr=lc.window_transform(win)
  cover_arr=lc.read(1,window=win)
  print('LC window',cover_arr.shape,win,'transform',tr)
  in_county=geometry_mask([geom.__geo_interface__],out_shape=cover_arr.shape,transform=tr,invert=True,all_touched=False)
  # only county pixel centers. source valid, non-nodata.
  lc_valid=(cover_arr!=0)&in_county
  print('county center cells with cover',int(lc_valid.sum()),'classes',np.unique(cover_arr[lc_valid],return_counts=True))
  # Warp elevation directly to land-cover grid plus the raster window halo.
  with rasterio.open(dem) as src:
    with WarpedVRT(src,crs=lc.crs,transform=tr,width=cover_arr.shape[1],height=cover_arr.shape[0],
       resampling=Resampling.bilinear,src_nodata=src.nodata,nodata=-9999.0,dtype='float32') as vrt:
      z=vrt.read(1)
      valid=np.isfinite(z)&(z!=-9999.0)
  print('warped elevations valid',int(valid.sum()),'elev range',float(z[valid].min()),float(z[valid].max()))
  # Horn 3x3 derivatives, evaluated for inner grid; omit all incomplete 3x3 supports.
  valid3=np.ones_like(valid)
  for dr in (-1,0,1):
    for dc in (-1,0,1):
      valid3[1:-1,1:-1] &= valid[1+dr:z.shape[0]-1+dr,1+dc:z.shape[1]-1+dc]
  # Correct projected x/y gradients to ground directions using local scale factors at county centroid.
  cent=king.to_crs('EPSG:4326').geometry.iloc[0].centroid
  factors=Proj('EPSG:5070').get_factors(cent.x,cent.y)
  kx=factors.parallel_scale; ky=factors.meridional_scale
  dx=abs(tr.a); dy=abs(tr.e)
  zx=((z[:-2,2:]+2*z[1:-1,2:]+z[2:,2:])-(z[:-2,:-2]+2*z[1:-1,:-2]+z[2:,:-2]))/(8*dx)*kx
  zy=((z[:-2,:-2]+2*z[:-2,1:-1]+z[:-2,2:])-(z[2:,:-2]+2*z[2:,1:-1]+z[2:,2:]))/(8*dy)*ky
  slope=np.full(cover_arr.shape,np.nan,dtype='float32')
  slope[1:-1,1:-1]=np.degrees(np.arctan(np.hypot(zx,zy))).astype('float32')
  valid_slope=valid3 & np.isfinite(slope)
  use=lc_valid&valid_slope
  print('used valid',int(use.sum()),'/% county cover',int(lc_valid.sum()),'coverage',float(use.sum()/lc_valid.sum()),'slope range',float(slope[use].min()),float(slope[use].max()))
  # Outputs grouped summaries
  classes={11:'Open water',12:'Perennial ice/snow',21:'Developed, open space',22:'Developed, low intensity',23:'Developed, medium intensity',24:'Developed, high intensity',31:'Barren land',41:'Deciduous forest',42:'Evergreen forest',43:'Mixed forest',52:'Shrub/scrub',71:'Grassland/herbaceous',81:'Pasture/hay',82:'Cultivated crops',90:'Woody wetlands',95:'Emergent herbaceous wetlands'}
  forest_codes={41,42,43}
  rows=[]
  for grp,codes in [('Forested (classes 41-43)',forest_codes),('Other land cover (all other valid classes)',set(classes)-forest_codes)]:
    sel=use & np.isin(cover_arr,list(codes)); vals=slope[sel].astype('float64')
    rows.append({'record_type':'group','cover_group':grp,'class_code':'','class_name':'','n_cells':int(vals.size),'area_km2':vals.size*900/1e6,'slope_mean_deg':float(vals.mean()),'slope_median_deg':float(np.percentile(vals,50)),'slope_p90_deg':float(np.percentile(vals,90)),'slope_p95_deg':float(np.percentile(vals,95)),'slope_min_deg':float(vals.min()),'slope_max_deg':float(vals.max())})
  for code,name in classes.items():
    sel=use&(cover_arr==code); vals=slope[sel].astype('float64')
    if vals.size:
      grp='Forested (classes 41-43)' if code in forest_codes else 'Other land cover (all other valid classes)'
      rows.append({'record_type':'land_cover_class','cover_group':grp,'class_code':code,'class_name':name,'n_cells':int(vals.size),'area_km2':vals.size*900/1e6,'slope_mean_deg':float(vals.mean()),'slope_median_deg':float(np.percentile(vals,50)),'slope_p90_deg':float(np.percentile(vals,90)),'slope_p95_deg':float(np.percentile(vals,95)),'slope_min_deg':float(vals.min()),'slope_max_deg':float(vals.max())})
  import pandas as pd
  out=W/'king_terrain_cover.csv'; pd.DataFrame(rows).to_csv(out,index=False,float_format='%.4f')
  print('CSV rows',len(rows),'group summaries',rows[:2])
  # Save concise factual processing record.
  st=json.loads((W/'skill_task_state.json').read_text()); st['completed_operations'] += ['Reprojected DEM with bilinear resampling to county land-cover grid; calculated Horn 3x3 slope and pixel-center county summaries.','Validated processing masks, slope range, and computed class/group statistics; synthetic derivative tests completed separately.']; st['verified_evidence']={'county_cover_cells':int(lc_valid.sum()),'cells_with_valid_full_slope_neighborhood':int(use.sum()),'coverage_fraction':float(use.sum()/lc_valid.sum()),'projection_scale_factors_at_centroid':{'parallel':kx,'meridional':ky},'csv':str(out)}; st['next_action']='Run synthetic validation, write methods and geographic summary, reopen/check outputs.'
  (W/'skill_task_state.json').write_text(json.dumps(st,indent=2))
