import os, numpy as np, pandas as pd, geopandas as gpd
from shapely.geometry import box, Point
from sklearn.neighbors import KernelDensity
from scipy.stats import spearmanr
root=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
county=gpd.read_file(os.path.join(root,'counties.geojson'))
harris=county[county.GEOID.astype(str).str.zfill(5)=='48201'].to_crs(26915).copy()
H=harris.geometry.iloc[0]; aoi=H.buffer(50000)
raw=pd.read_csv(os.path.join(root,'hospitals.csv'))
pts=gpd.GeoDataFrame(raw,geometry=gpd.points_from_xy(raw.longitude,raw.latitude),crs='EPSG:4326').to_crs(26915)
# Grid cells have 2 km sides; centers are inside the study buffer.
res=2000; xmin,ymin,xmax,ymax=aoi.bounds
xs=np.arange(np.floor(xmin/res)*res,np.ceil(xmax/res)*res,res)
ys=np.arange(np.floor(ymin/res)*res,np.ceil(ymax/res)*res,res)
polys=[]; centers=[]
for x in xs:
 for y in ys:
  xx,yy=x+res/2,y+res/2
  if aoi.covers(Point(xx,yy)):
   polys.append(box(x,y,x+res,y+res)); centers.append((xx,yy))
centers=np.asarray(centers)
# All source records within 120 km of buffered study area contribute to the largest bandwidth;
# farther records are beyond four bandwidths and numerically immaterial.
kmask=pts.geometry.distance(aoi)<=120000
kpts=pts.loc[kmask]
xy=np.array([(p.x,p.y) for p in kpts.geometry])
density={}
for bw in (10000,30000):
 kde=KernelDensity(kernel='gaussian',bandwidth=bw).fit(xy)
 density[bw]=np.exp(kde.score_samples(centers))*1e6
# Make grid output
cells=gpd.GeoDataFrame({'cell_id':np.arange(len(polys),dtype='int32'),
                        'kde_10km':density[10000], 'kde_30km':density[30000],
                        'grid_res_km':2.0},geometry=polys,crs='EPSG:26915')
# retain contextual point records within 50 km buffer
mappts=pts.loc[pts.geometry.intersects(aoi)].copy()
point_cols=['hospital_id','name','state','county','county_fips','latitude','longitude','beds','type','status','source','geometry']
mappts=mappts[point_cols]
# metrics
v10,v30=density[10000],density[30000]
n_top=int(np.ceil(.10*len(centers)))
i10=set(np.argpartition(v10,-n_top)[-n_top:].tolist()); i30=set(np.argpartition(v30,-n_top)[-n_top:].tolist())
inter=len(i10&i30); union=len(i10|i30)
rho=float(spearmanr(v10,v30).statistic)
peak10,peak30=centers[np.argmax(v10)],centers[np.argmax(v30)]
peakdist=float(np.linalg.norm(peak10-peak30)/1000)
records=[]
def add(metric,scale,value,unit,interpretation): records.append({'metric':metric,'scale':scale,'value':value,'unit':unit,'interpretation':interpretation})
for bw,v in [(10,v10),(30,v30)]:
 label=f'{bw} km'
 for name,val,unit,note in [('median',np.median(v),'recorded hospitals/km²','Across cell centers inside the 50-km buffered study area.'),
                           ('90th_percentile',np.quantile(v,.9),'recorded hospitals/km²','Across cell centers inside the 50-km buffered study area.'),
                           ('maximum',np.max(v),'recorded hospitals/km²','Maximum cell-center Gaussian KDE estimate.')]: add(name,label,float(val),unit,note)
add('grid_cell_count','both',int(len(centers)),'2-km cell centers','Same spatial support at both scales; cells retained when their center lies within the study buffer.')
add('recorded_points_inside_Harris_County','not scale-dependent',int(pts.geometry.intersects(H).sum()),'records','Spatial inclusion based on point intersection with Harris County polygon.')
add('recorded_points_inside_50km_buffer','not scale-dependent',int(len(mappts)),'records','Spatial inclusion; all statuses and facility types retained.')
add('KDE_input_records','not scale-dependent',int(len(kpts)),'records','Within 120 km of the study buffer, supplying nearby influence for the 30-km bandwidth.')
add('Spearman_rank_correlation','10 vs 30 km',rho,'correlation','Correlation of intensity ranks across identical grid cell centers.')
add('top_decile_intersection','10 vs 30 km',inter,'cells',f'Intersection of top {n_top} cells (ceil of 10% of grid).')
add('top_decile_overlap_fraction','10 vs 30 km',inter/n_top,'fraction',f'Intersection divided by {n_top} cells in either top-decile set.')
add('top_decile_Jaccard','10 vs 30 km',inter/union,'index','Intersection / union of the two top-decile cell sets.')
add('peak_location_displacement','10 vs 30 km',peakdist,'km','Euclidean distance between maximum-intensity cell centers.')
pd.DataFrame(records).to_csv(os.path.join(ws,'scale_sensitivity.csv'),index=False,float_format='%.10g')
# Write GeoPackage with three useful layers.
gpkg=os.path.join(ws,'harris_hospital_intensity.gpkg')
if os.path.exists(gpkg): os.remove(gpkg)
cells.to_file(gpkg,layer='intensity_grid',driver='GPKG',index=False)
harris[['GEOID','NAME','geometry']].to_file(gpkg,layer='harris_county',driver='GPKG',index=False)
mappts.to_file(gpkg,layer='hospitals_within_50km',driver='GPKG',index=False)
print('wrote',[(f,os.path.getsize(os.path.join(ws,f))) for f in os.listdir(ws) if not f.startswith('_')])
# Reopen and validate structure/counts/value ranges
for layer in gpd.list_layers(gpkg).name:
 g=gpd.read_file(gpkg,layer=layer); print(layer,len(g),g.crs.to_string(),g.geometry.is_valid.all())
print('Density ranges',float(v10.min()),float(v10.max()),float(v30.min()),float(v30.max()))
print('metrics',rho,inter/n_top,inter/union,peakdist,'peak10',peak10.tolist(),'peak30',peak30.tolist())