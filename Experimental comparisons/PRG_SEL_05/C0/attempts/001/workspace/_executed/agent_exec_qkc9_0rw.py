import geopandas as gpd, shapely, pathlib, os, time, numpy as np
r=pathlib.Path(os.environ['AGENT_DATA_DIR']); t=gpd.read_file(r/'tracts_wa.gpkg',layer='tracts',where="COUNTYFP='033'")
roads=gpd.read_file(r/'roads_wa.gpkg',layer='roads')
pts=gpd.GeoSeries(gpd.points_from_xy(t.INTPTLON.astype(float),t.INTPTLAT.astype(float)),crs=4326).to_crs(26910)
rp=roads.to_crs(26910)
start=time.time(); tree=shapely.STRtree(rp.geometry.array); print('tree',time.time()-start)
start=time.time(); inds,d=tree.query_nearest(pts.array,all_matches=False,return_distance=True); print(inds.shape,d.shape,time.time()-start, d.min(),np.median(d),d.max())
print(inds[:,:5],d[:5])
# brute force subset random 12 against all roads distances vectorized
rng=np.random.default_rng(20250608); ss=np.sort(rng.choice(len(t),12,replace=False)); errors=[]
for i in ss:
 ds=shapely.distance(rp.geometry.array,pts.iloc[i]); j=int(np.argmin(ds)); errors.append(abs(float(ds[j])-float(d[i])))
print('subset',ss.tolist(),'max error',max(errors),'all exact',errors)
print('nearest road counties subset',roads.iloc[inds[1,ss]].county_geoid.value_counts().to_dict())