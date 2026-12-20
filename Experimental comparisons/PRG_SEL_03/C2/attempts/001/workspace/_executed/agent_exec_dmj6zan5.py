import os,pathlib,geopandas as gpd, shapely
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); c=gpd.read_file(D/'counties.geojson'); c=c[c.GEOID=='42027']; r=gpd.read_file(D/'roads_pa.gpkg',layer='roads',bbox=tuple(c.total_bounds)); a=c.geometry.union_all(); s=r[r.geometry.intersects(a)]; z=shapely.intersection(s.geometry.array,a)
zg=gpd.GeoSeries(z,crs=r.crs).to_crs('EPSG:26918'); ag=c.to_crs('EPSG:26918').geometry.union_all()
for i,g in enumerate(zg):
 d=g.difference(ag)
 if d.length>50:
  src=s.iloc[i]; print('i',i,src.LINEARID,'source type',src.geometry.geom_type,'z type',z[i].geom_type,'zlen',z[i].length,'projected len',g.length,'outside m',d.length,'bounds',g.bounds,'outside bounds',d.bounds)
  print('geo source bounds',src.geometry.bounds,'geo clip bounds',z[i].bounds,'source length',src.geometry.length,'clip diff native',z[i].difference(a).length)
  break
