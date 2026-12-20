import geopandas as gpd,pathlib,os,numpy as np
r=pathlib.Path(os.environ['AGENT_DATA_DIR']); c=gpd.read_file(r/'counties.geojson'); t=gpd.read_file(r/'tracts_fl.gpkg'); co=c[c.GEOID=='12086'].to_crs(5070).geometry.iloc[0]; d=t[(t.STATEFP=='12')&(t.COUNTYFP=='086')].to_crs(5070)
a=d.area; ins=np.array([g.intersection(co).area for g in d.geometry]); out=a.to_numpy()-ins
for tol in [1,100,1000,10000,100000]: print(tol,'m2 with outside >',sum(out>tol),'fully outside in area < tol',sum(ins<tol),'with county coverage <99.9',sum(ins/a.to_numpy()<.999))
print('inside county if tract area coverage less .99 count',sum(ins/a.to_numpy()<.99))