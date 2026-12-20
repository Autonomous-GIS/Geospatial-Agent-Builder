import os, math, json
from pathlib import Path
import numpy as np, rasterio, geopandas as gpd, pandas as pd
from rasterio.windows import from_bounds, Window
from rasterio.vrt import WarpedVRT
from rasterio.enums import Resampling
from rasterio.features import geometry_mask
from rasterio.warp import reproject
from affine import Affine
from pyproj import Proj
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
g=gpd.read_file(D/'counties.geojson'); county=g[(g.NAME=='King')&(g.STATEFP=='53')].to_crs('EPSG:5070'); geom=county.geometry.iloc[0]
with rasterio.open(D/'landcover_wa.tif') as lc:
 raw=from_bounds(*geom.bounds,transform=lc.transform)
 c0=max(0,math.floor(raw.col_off)-1); r0=max(0,math.floor(raw.row_off)-1); c1=min(lc.width,math.ceil(raw.col_off+raw.width)+1); r1=min(lc.height,math.ceil(raw.row_off+raw.height)+1)
 win=Window(c0,r0,c1-c0,r1-r0); cover=lc.read(1,window=win); cover_tr=lc.window_transform(win)
 county_mask=geometry_mask([geom.__geo_interface__],out_shape=cover.shape,transform=cover_tr,invert=True,all_touched=False)
 lcv=(cover!=0)&county_mask
 # UTM zone 10N, conformal projection, local metric terrain grid.
 county_utm=county.to_crs('EPSG:32610'); xmin,ymin,xmax,ymax=county_utm.total_bounds
 res=30.0; left=math.floor(xmin/res)*res-2*res; top=math.ceil(ymax/res)*res+2*res
 width=int(math.ceil((xmax+2*res-left)/res)); height=int(math.ceil((top-(ymin-2*res))/res)); utm_tr=Affine(res,0,left,0,-res,top)
 print('UTM grid',width,height,utm_tr)
 with rasterio.open(D/'elevation_wa.tif') as src:
  with WarpedVRT(src,crs='EPSG:32610',transform=utm_tr,width=width,height=height,resampling=Resampling.bilinear,src_nodata=src.nodata,nodata=-9999.,dtype='float32') as vrt:
   z=vrt.read(1)
 valid=np.isfinite(z)&(z!=-9999)
 # Horn 3x3 gradient, use conformal UTM grid distances and local projection scale correction.
 valid3=np.zeros_like(valid); valid3[1:-1,1:-1]=True
 for dr in (-1,0,1):
  for dc in (-1,0,1): valid3[1:-1,1:-1] &= valid[1+dr:z.shape[0]-1+dr,1+dc:z.shape[1]-1+dc]
 zx=((z[:-2,2:]+2*z[1:-1,2:]+z[2:,2:])-(z[:-2,:-2]+2*z[1:-1,:-2]+z[2:,:-2]))/(8*res)
 zy=((z[:-2,:-2]+2*z[:-2,1:-1]+z[:-2,2:])-(z[2:,:-2]+2*z[2:,1:-1]+z[2:,2:]))/(8*res)
 cent=county.geometry.iloc[0].centroid; cent_ll=gpd.GeoSeries([cent],crs='EPSG:5070').to_crs('EPSG:4326').iloc[0]
 fk=Proj('EPSG:32610').get_factors(cent_ll.x,cent_ll.y); k=fk.meridional_scale
 core=np.degrees(np.arctan(np.hypot(zx*k,zy*k))).astype('float32')
 slope=np.full(z.shape,-9999,dtype='float32'); slope[1:-1,1:-1]=core
 # Warp slope field to cover grid for per-cell assignment.
 dst=np.full(cover.shape,-9999,dtype='float32')
 reproject(slope,dst,src_transform=utm_tr,src_crs='EPSG:32610',src_nodata=-9999,dst_transform=cover_tr,dst_crs='EPSG:5070',dst_nodata=-9999,resampling=Resampling.bilinear)
 use=lcv&np.isfinite(dst)&(dst!=-9999)
 print('valid landcover, slope',lcv.sum(),use.sum(),'coverage',use.sum()/lcv.sum(),'slope range',dst[use].min(),dst[use].max(),'UTM scale',k)
 classes={11:'Open water',12:'Perennial ice/snow',21:'Developed, open space',22:'Developed, low intensity',23:'Developed, medium intensity',24:'Developed, high intensity',31:'Barren land',41:'Deciduous forest',42:'Evergreen forest',43:'Mixed forest',52:'Shrub/scrub',71:'Grassland/herbaceous',81:'Pasture/hay',82:'Cultivated crops',90:'Woody wetlands',95:'Emergent herbaceous wetlands'}
 forest={41,42,43}; rows=[]
 groups=[('Forested (classes 41-43)',forest),('Other land cover (all other valid classes)',set(classes)-forest)]
 for name,codes in groups:
  v=dst[use&np.isin(cover,list(codes))].astype('float64')
  rows.append(dict(record_type='group',cover_group=name,class_code='',class_name='',n_cells=len(v),area_km2=len(v)*900/1e6,slope_mean_deg=v.mean(),slope_median_deg=np.percentile(v,50),slope_p90_deg=np.percentile(v,90),slope_p95_deg=np.percentile(v,95),slope_min_deg=v.min(),slope_max_deg=v.max()))
 for code,label in classes.items():
  v=dst[use&(cover==code)].astype('float64')
  rows.append(dict(record_type='land_cover_class',cover_group=groups[0][0] if code in forest else groups[1][0],class_code=code,class_name=label,n_cells=len(v),area_km2=len(v)*900/1e6,slope_mean_deg=v.mean(),slope_median_deg=np.percentile(v,50),slope_p90_deg=np.percentile(v,90),slope_p95_deg=np.percentile(v,95),slope_min_deg=v.min(),slope_max_deg=v.max()))
 pd.DataFrame(rows).to_csv(W/'king_terrain_cover.csv',index=False,float_format='%.4f')
 # retain diagnostic arrays for plotting only in this process
 print('groups',rows[:2])
 # create compact arrays for map if wanted: transform geographic grid footprint
 import matplotlib.pyplot as plt
 from matplotlib.colors import ListedColormap
 fig,ax=plt.subplots(1,2,figsize=(12,6),constrained_layout=True)
 m=np.where(use,dst,np.nan)
 im=ax[0].imshow(m,extent=(cover_tr.c,cover_tr.c+cover.shape[1]*30,cover_tr.f-cover.shape[0]*30,cover_tr.f),origin='upper',cmap='terrain',vmin=0,vmax=40)
 ax[0].set_title('Horn slope (degrees)'); fig.colorbar(im,ax=ax[0],shrink=.72)
 groupmap=np.full(cover.shape,np.nan); groupmap[use&np.isin(cover,list(forest))]=1; groupmap[use&~np.isin(cover,list(forest))]=0
 ax[1].imshow(groupmap,extent=(cover_tr.c,cover_tr.c+cover.shape[1]*30,cover_tr.f-cover.shape[0]*30,cover_tr.f),origin='upper',cmap=ListedColormap(['#b9c0c4','#276b3b']),vmin=0,vmax=1)
 ax[1].set_title('Cover group: other (gray) / forest 41–43 (green)')
 for a in ax: a.set_axis_off()
 fig.suptitle('King County, WA — cell-level terrain/cover diagnostic'); fig.savefig(W/'king_terrain_diagnostic.png',dpi=140); plt.close(fig)
 # Write processing comparison into state
 st=json.loads((W/'skill_task_state.json').read_text()); st['completed_operations'].append('Audited projected-coordinate orientation; recomputed slope in conformal UTM 10N, resampled it to the cover grid, and replaced CSV summaries.'); st['verified_evidence']['projected_slope_method']={'crs':'EPSG:32610','local_scale_factor_at_projected_county_centroid':k,'cells_with_valid_slope_support':int(use.sum()),'coverage_fraction':float(use.sum()/lcv.sum()),'diagnostic_image':'king_terrain_diagnostic.png','group_rows':rows[:2]}; st['validation_gates']['projection_units_scale']='Pass with updated conformal-UTM method: Horn derivatives computed in 30 m UTM grid; local conformal scale factor applied at county centroid; slope resampled to aligned land-cover grid.'; st['next_action']='Inspect diagnostic map and update methods and geographic summary to describe final UTM workflow.'; (W/'skill_task_state.json').write_text(json.dumps(st,indent=2))
