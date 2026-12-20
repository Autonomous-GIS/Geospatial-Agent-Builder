import os, math, warnings
import numpy as np, pandas as pd, geopandas as gpd
from shapely.geometry import box, Point
from scipy.ndimage import gaussian_filter
from scipy.stats import pearsonr, spearmanr
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE'])
h=pd.read_csv(root/'hospitals.csv'); c=gpd.read_file(root/'counties.geojson')
# Harris county in supplied county boundaries
harris=c[c.GEOID.astype(str).str.zfill(5)=='48201'].copy()
assert len(harris)==1 and harris.crs is not None
crs_m='EPSG:32615'
harris_m=harris.to_crs(crs_m); hgeom=harris_m.geometry.iloc[0]
study_geom=hgeom.buffer(50000)
# coordinate validation then project all valid recorded locations
valid=h.latitude.between(-90,90)&h.longitude.between(-180,180)&h.latitude.notna()&h.longitude.notna()
hv=h.loc[valid].copy(); pts=gpd.GeoDataFrame(hv,geometry=gpd.points_from_xy(hv.longitude,hv.latitude),crs='EPSG:4326').to_crs(crs_m)
# retain KDE input points within 80km of output study area (4 x broad bandwidth); boundaries don't truncate neighborhood
kde=pts[pts.geometry.within(study_geom.buffer(80000))].copy()
inside=pts[pts.geometry.within(study_geom)].copy()
# grid resolution and aligned bounds, with 4sigma margin to avoid convolution edge effects
res=1000.0; sigmas=[5000.,20000.]
minx,miny,maxx,maxy=study_geom.bounds; margin=4*max(sigmas)
x0=math.floor((minx-margin)/res)*res; x1=math.ceil((maxx+margin)/res)*res
y0=math.floor((miny-margin)/res)*res; y1=math.ceil((maxy+margin)/res)*res
xe=np.arange(x0,x1+res,res); ye=np.arange(y0,y1+res,res)
# histogram axes are y, x; each input location contributes one record
hist,_,_=np.histogram2d(kde.geometry.y,kde.geometry.x,bins=(ye,xe))
arrs={};
for s in sigmas:
    # normalized Gaussian KDE in records per square km. gaussian_filter has unit sum.
    arrs[int(s/1000)]=gaussian_filter(hist,sigma=s/res,mode='constant',truncate=4.0)/(res/1000)**2
# centers of cells that fall within study polygon
xs=(xe[:-1]+xe[1:])/2; ys=(ye[:-1]+ye[1:])/2
xx,yy=np.meshgrid(xs,ys)
centers=gpd.GeoSeries(gpd.points_from_xy(xx.ravel(),yy.ravel()),crs=crs_m)
mask=np.asarray(centers.within(study_geom)).reshape(hist.shape)
ri,ci=np.where(mask)
print('Harris, study area km2',round(hgeom.area/1e6,2),round(study_geom.area/1e6,2),'KDE pts',len(kde),'inside',len(inside),'grid cells',len(ri))
vals={k:v[mask] for k,v in arrs.items()}
# summaries / comparison
metrics=[]
for k,v in vals.items():
    metrics.append({'metric':'mean_cell_intensity_records_per_km2','scale_km':k,'value':float(np.mean(v))})
    metrics.append({'metric':'median_cell_intensity_records_per_km2','scale_km':k,'value':float(np.median(v))})
    metrics.append({'metric':'maximum_cell_intensity_records_per_km2','scale_km':k,'value':float(np.max(v))})
    metrics.append({'metric':'total_intensity_integral_records_approx','scale_km':k,'value':float(np.sum(v)*(res/1000)**2)})
    threshold=np.quantile(v,.9)
    metrics.append({'metric':'top_decile_threshold_records_per_km2','scale_km':k,'value':float(threshold)})
    metrics.append({'metric':'top_decile_share_of_integrated_intensity','scale_km':k,'value':float(v[v>=threshold].sum()/v.sum())})
# scale comparison
v5=vals[5]; v20=vals[20]; t5=np.quantile(v5,.9);t20=np.quantile(v20,.9)
metrics += [
 {'metric':'pearson_correlation_5km_vs_20km_cells','scale_km':'comparison','value':float(pearsonr(v5,v20).statistic)},
 {'metric':'spearman_correlation_5km_vs_20km_cells','scale_km':'comparison','value':float(spearmanr(v5,v20).statistic)},
 {'metric':'top_decile_overlap_fraction_of_5km_top_decile','scale_km':'comparison','value':float(np.sum((v5>=t5)&(v20>=t20))/np.sum(v5>=t5))},
 {'metric':'max_intensity_ratio_5km_to_20km','scale_km':'comparison','value':float(v5.max()/v20.max())},
]
# write grid polygons and key attributes
from shapely.geometry import Polygon
geoms=[]
for r,col in zip(ri,ci):
    x,y=xe[col],ye[r]
    geoms.append(box(x,y,x+res,y+res))
grid=gpd.GeoDataFrame({'kde_5km':arrs[5][ri,ci], 'kde_20km':arrs[20][ri,ci], 'cell_km':1},geometry=geoms,crs=crs_m)
gpkg=out/'harris_hospital_intensity.gpkg'
if gpkg.exists(): gpkg.unlink()
grid.to_file(gpkg,layer='intensity_grid',driver='GPKG',engine='pyogrio')
# area layers
area=gpd.GeoDataFrame({'name':['Harris County + 50 km buffer'],'buffer_km':[50]},geometry=[study_geom],crs=crs_m)
area.to_file(gpkg,layer='study_area',driver='GPKG',engine='pyogrio')
harris_m[['GEOID','NAME','geometry']].to_file(gpkg,layer='harris_county',driver='GPKG',engine='pyogrio')
# hospital points within analysis/output extent; retain basic descriptive fields only
cols=['hospital_id','name','state','county','status','type','beds','geometry']
inside[cols].to_file(gpkg,layer='hospitals_in_study_area',driver='GPKG',engine='pyogrio')
# CSV and method docs
pd.DataFrame(metrics).to_csv(out/'scale_sensitivity.csv',index=False)
print('written',gpkg.stat().st_size, 'hospital points in area',len(inside),'KDE input',len(kde)); print(pd.DataFrame(metrics).to_string(index=False))