import geopandas as gpd,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'watershed_boundary_a.gpkg');g=gpd.read_file(p)
h=g[g.huc12.notna()][['huc12','name','areasqkm','tohuc']]
target='020503061107'
print('Subbasins directly flowing to target')
print(h[h.tohuc==target].to_string(index=False))
print('Relevant codes around Conestoga')
print(h[h.huc12.str.startswith('0205030610')|h.huc12.str.startswith('0205030611')][['huc12','name','areasqkm','tohuc']].sort_values('huc12').to_string(index=False))