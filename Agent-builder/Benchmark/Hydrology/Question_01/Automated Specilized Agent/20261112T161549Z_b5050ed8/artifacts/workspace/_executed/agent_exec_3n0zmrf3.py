import os, geopandas as gpd
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(D/'H02_regional.gpkg')
h8=g[g.huc8=='02050306'].to_crs('EPSG:26918'); h12=g[g.huc12.notna() & (g.huc12.str[:8]=='02050306')].to_crs('EPSG:26918')
parent=h8.geometry.iloc[0]; u=h12.geometry.union_all()
print('HUC8 projected geom km2',parent.area/1e6)
print('HUC12 union geom km2',u.area/1e6,'share',u.area/parent.area*100)
print('huc12 attr sum',h12.areasqkm.sum(),'number',len(h12))
print('uncovered parent fraction',parent.difference(u).area/parent.area*100,'outside',u.difference(parent).area/parent.area*100)
