import geopandas as gpd, pathlib, os, pandas as pd, shapely
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); cc=gpd.read_file(D/'counties.geojson'); cc=cc[cc.GEOID=='42027']
r=gpd.read_file(D/'roads_pa.gpkg',layer='roads',bbox=tuple(cc.total_bounds),columns=['LINEARID','county_geoid'])
mask=cc.geometry.union_all(); m1=r.geometry.intersects(mask)
rm=r.to_crs('EPSG:26918'); am=cc.to_crs('EPSG:26918').geometry.union_all(); m2=rm.geometry.intersects(am)
print('native/projected',m1.sum(),m2.sum(),'differences',int((m1!=m2).sum()))
for i in r.index[m1!=m2][:10]:
 print(i,r.loc[i,['LINEARID','county_geoid']].to_dict(),'native',m1[i], 'projected',m2[i], 'origbounds',r.geometry[i].bounds,'projbounds',rm.geometry[i].bounds)
