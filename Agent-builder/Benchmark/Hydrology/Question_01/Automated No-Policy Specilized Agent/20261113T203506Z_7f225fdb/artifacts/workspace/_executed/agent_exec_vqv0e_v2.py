import geopandas as gpd, os
from shapely.geometry import Point
p=os.path.join(os.environ['AGENT_DATA_DIR'],'H02_regional.gpkg'); g=gpd.read_file(p)
out=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'conestoga_outlet.gpkg')).to_crs(g.crs).geometry.iloc[0]
print('outlet',out.x,out.y)
for i,r in g.iterrows():
 if r.geometry.covers(out): print(r[['source_layer','huc8','huc12','name','areasqkm','tohuc']].to_dict())
print('HUC8:')
print(g[g.huc8.notna()][['huc8','name','areasqkm']].to_string(index=False))
print('HUC12 upper/lower Conestoga sequence')
print(g[g.huc12.astype(str).str.startswith('0205030611')][['huc12','name','areasqkm','tohuc']].sort_values('huc12').to_string(index=False))