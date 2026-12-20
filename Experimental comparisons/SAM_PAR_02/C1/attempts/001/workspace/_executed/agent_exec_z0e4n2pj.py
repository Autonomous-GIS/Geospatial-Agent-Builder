import os, numpy as np, pandas as pd, geopandas as gpd
from shapely.geometry import box
from scipy.stats import pearsonr, spearmanr
root=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
h=pd.read_csv(root+'/hospitals.csv'); c=gpd.read_file(root+'/counties.geojson')
county=c.loc[c['GEOID'].astype(str)=='48201'].to_crs('EPSG:32615')
W=county.geometry.union_all() if hasattr(county.geometry,'union_all') else county.geometry.unary_union
sub=h[(h.state.astype(str).str.upper()=='TX') & (h.county.astype(str).str.upper()=='HARRIS')].copy()
sub['latitude']=pd.to_numeric(sub.latitude,errors='coerce'); sub['longitude']=pd.to_numeric(sub.longitude,errors='coerce')
sub=sub.dropna(subset=['latitude','longitude'])
pts=gpd.GeoDataFrame(sub,geometry=gpd.points_from_xy(sub.longitude,sub.latitude),crs='EPSG:4326').to_crs('EPSG:32615')
pts=pts.loc[pts.geometry.map(W.covers)].copy()
# 500 m fishnet, clipped to Harris County. Keep only positive-area pieces.
xmin,ymin,xmax,ymax=W.bounds; size=500.0
xs=np.arange(np.floor(xmin/size)*size,np.ceil(xmax/size)*size,size)
ys=np.arange(np.floor(ymin/size)*size,np.ceil(ymax/size)*size,size)
polys=[]
for x in xs:
 for y in ys:
  cell=box(x,y,x+size,y+size)
  if W.intersects(cell):
   clipped=cell.intersection(W)
   if clipped.area>1e-5: polys.append(clipped)
grid=gpd.GeoDataFrame({'cell_id':np.arange(len(polys))},geometry=polys,crs='EPSG:32615')
areas=grid.geometry.area.to_numpy(); xy=np.array([[g.centroid.x,g.centroid.y] for g in grid.geometry])
P=np.array([[g.x,g.y] for g in pts.geometry])
# Per-event Gaussian kernels are discretely normalized inside the study window.
# Thus each event contributes one estimated count when integrated over clipped grid cells.
vals={}
for km in (2,5):
 h_m=km*1000.; d2=((xy[:,None,:]-P[None,:,:])**2).sum(axis=2)
 k=np.exp(-0.5*d2/h_m**2)/(2*np.pi*h_m**2)
 norms=(k*areas[:,None]).sum(axis=0)
 if np.any(norms<=0): raise ValueError('KDE normalization failed')
 intensity=(k/norms[None,:]).sum(axis=1)*1e6 # recorded hospitals per km2
 vals[km]=intensity
 grid[f'hospitals_{km}km_per_km2']=intensity
 grid['area_km2']=areas/1e6
# Summaries and sensitivity comparison
v2,v5=vals[2],vals[5]
peak={}
for km,v in vals.items():
 i=int(np.argmax(v)); lon,lat=gpd.GeoSeries([grid.geometry.iloc[i].centroid],crs=grid.crs).to_crs('EPSG:4326').iloc[0].x,gpd.GeoSeries([grid.geometry.iloc[i].centroid],crs=grid.crs).to_crs('EPSG:4326').iloc[0].y
 peak[km]=(i,lon,lat)
# highest 10% of cells, used as a simple spatial-overlap indicator (not a significance test)
n_top=max(1,int(np.ceil(.10*len(grid))))
top={km:set(np.argsort(vals[km])[-n_top:].tolist()) for km in vals}
inter=top[2]&top[5]; union=top[2]|top[5]
# cell-area-weighted overlap / Jaccard
intersection_area=areas[list(inter)].sum() if inter else 0
union_area=areas[list(union)].sum()
jaccard=intersection_area/union_area if union_area else np.nan
corr=float(np.corrcoef(v2,v5)[0,1]); rho=float(spearmanr(v2,v5).statistic)
peak_dist=float(np.linalg.norm(xy[peak[2][0]]-xy[peak[5][0]]))
rows=[]
for km,v in vals.items():
 # area-weighted percentile approximation via expanded weights, use weighted quantile
 order=np.argsort(v); cum=np.cumsum(areas[order]); p95=float(v[order[np.searchsorted(cum,.95*cum[-1])]])
 rows.append({'bandwidth_km':km,'grid_cell_m':500,'events_in_window':len(pts),'estimated_total_events_integral':float(np.sum(v*areas/1e6)),
              'area_weighted_mean_per_km2':float(np.average(v,weights=areas)),'area_weighted_p95_per_km2':p95,
              'peak_per_km2':float(v.max()),'peak_lon':peak[km][1],'peak_lat':peak[km][2],
              'top_decile_cell_count':n_top,'top_decile_area_km2':float(areas[list(top[km])].sum()/1e6),
              'pearson_r_vs_other_scale':corr,'spearman_rho_vs_other_scale':rho,
              'peak_separation_from_other_scale_m':peak_dist,'top_decile_area_jaccard_vs_other_scale':jaccard})
sens=pd.DataFrame(rows)
sens.to_csv(os.path.join(out,'scale_sensitivity.csv'),index=False,float_format='%.6f')
# GeoPackage polygon grid
path=os.path.join(out,'harris_hospital_intensity.gpkg')
if os.path.exists(path): os.remove(path)
grid.to_file(path,layer='hospital_intensity',driver='GPKG',index=False)
print('grid cells',len(grid),'outputs',path,os.path.getsize(path)); print(sens.to_string(index=False)); print('integrals',[(k,float((vals[k]*areas/1e6).sum())) for k in vals])