import geopandas as gpd, pandas as pd, numpy as np, os, time
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']; h=pd.read_csv(D+'/hospitals.csv')
hx=h[(h.state.astype(str).str.upper()=='TX') & (h.county.astype(str).str.upper()=='TRAVIS') & (h.status.astype(str).str.upper()=='OPEN')].copy()
pts=gpd.GeoDataFrame(hx,geometry=gpd.points_from_xy(hx.longitude,hx.latitude),crs='EPSG:4326').to_crs('EPSG:26914')
# broad enough bbox for 5 km around all sites, in geographic coordinates
bbox=(-98.04,30.14,-97.61,30.47)
t=time.time(); roads=gpd.read_file(D+'/roads_tx.gpkg',layer='roads',bbox=bbox); print('loaded',len(roads),'in',round(time.time()-t,1),'sec',roads.crs,roads.columns.tolist())
roads=roads.to_crs('EPSG:26914')
# only road lines in metric neighborhoods, intersect + clip exact line length to circle
sidx=roads.sindex
rows=[]
for (_,site), p in zip(hx.iterrows(),pts.geometry):
 rec={k:site[k] for k in ['hospital_id','name','state','county','county_fips','latitude','longitude','beds','type','status'] if k in site.index}
 for r in (1000,5000):
  buf=p.buffer(r,quad_segs=64)
  ids=sidx.query(buf,predicate='intersects')
  geoms=roads.geometry.iloc[ids]
  inter=geoms.intersection(buf)
  lengths=inter.length
  # count road source features with positive length inside buffer
  positive=lengths>0
  km=lengths[positive].sum()/1000
  area=buf.area/1e6
  rec[f'road_length_km_{r//1000}km']=km
  rec[f'road_density_km_per_km2_{r//1000}km']=km/area
  rec[f'road_feature_count_{r//1000}km']=int(positive.sum())
 rows.append(rec)
out=pd.DataFrame(rows)
out.to_csv(W+'/hospital_road_context.csv',index=False,float_format='%.6f')
print(out.shape); print(out[['road_length_km_1km','road_length_km_5km']].describe().round(2).to_string()); print(out.head(3).to_string(index=False))