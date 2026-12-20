import os,pathlib,geopandas as gpd,shapely,numpy as np
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); c=gpd.read_file(D/'counties.geojson'); c=c[c.GEOID=='42027']; r=gpd.read_file(D/'roads_pa.gpkg',layer='roads',bbox=tuple(c.total_bounds)); a=c.geometry.union_all(); s=r[r.geometry.intersects(a)]; rm=s.to_crs('EPSG:26918'); am=c.to_crs('EPSG:26918').geometry.union_all(); z=shapely.intersection(rm.geometry.array,am)
print('selected source',len(s),'projected clips empty',sum(g.is_empty for g in z),'zero len',sum(g.length==0 for g in z),'types',__import__('collections').Counter(g.geom_type for g in z))
for i,g in enumerate(z):
 if g.is_empty or g.length==0: print(s.iloc[i].LINEARID,'source geom len',s.geometry.iloc[i].length,'source dist',a.distance(s.geometry.iloc[i]))
print('covers',sum(not am.covers(g) for g in z),'total km',sum(g.length for g in z)/1000)
