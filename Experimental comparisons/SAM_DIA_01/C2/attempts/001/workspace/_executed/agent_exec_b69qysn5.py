import geopandas as gpd,pathlib,os
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); crs='EPSG:26918'
r=gpd.read_file(root/'roads_pa.gpkg',layer='roads');r=r[r.county_geoid=='42027'].to_crs(crs); c=gpd.read_file(root/'counties.geojson'); c=c[c.GEOID.astype(str)=='42027'].to_crs(crs).geometry.iloc[0]
gs=r.geometry.map(lambda x:x.intersection(c))
from collections import Counter
print(Counter((g.geom_type,round(g.length,8)==0) for g in gs))
print('positive',sum(g.length>1e-8 for g in gs),'sum',sum(g.length for g in gs)/1000)
