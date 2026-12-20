import geopandas as gpd, shapely, os, json, numpy as np
b=os.environ['AGENT_DATA_DIR']
t=gpd.read_file(os.path.join(b,'tracts_pa.gpkg'),where="COUNTYFP='027' AND STATEFP='42'").to_crs(26918)
c=gpd.read_file(os.path.join(b,'counties.geojson')); c=c[c.GEOID=='42027'].to_crs(26918).geometry.iloc[0]
print('tracts',len(t),'county area km2',c.area/1e6,'tract union km2',t.geometry.union_all().area/1e6,'diff',c.symmetric_difference(t.geometry.union_all()).area/1e6)
print('invalid',sum(~t.is_valid))
r=gpd.read_file(os.path.join(b,'roads_pa.gpkg'),where="county_geoid='42027'").to_crs(26918)
print('selected',len(r),'outside county features',sum(~r.intersects(c)),'outside fraction length',sum(r.geometry.difference(c).length)/sum(r.length))
print('nonzero length',sum(r.length>0),'feature length km',r.length.sum()/1000)
