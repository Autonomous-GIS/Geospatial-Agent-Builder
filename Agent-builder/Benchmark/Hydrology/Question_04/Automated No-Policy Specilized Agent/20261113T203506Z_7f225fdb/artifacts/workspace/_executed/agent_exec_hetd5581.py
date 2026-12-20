import geopandas as gpd,os
D=os.environ['AGENT_DATA_DIR'];a=gpd.read_file(os.path.join(D,'watershed_boundary_a.gpkg'));b=gpd.read_file(os.path.join(D,'watershed_boundary_b.gpkg'))
print('same fields nongeom by objectid')
for c in a.columns:
 if c in ('objectid','geometry'): continue
 aa=a.set_index('objectid')[c].sort_index().fillna('NA');bb=b.set_index('objectid')[c].sort_index().fillna('NA')
 if not aa.equals(bb):print(c)
print(a[['objectid','huc8','huc12','name','hutype','humod','tohuc','areasqkm','areaacres','loaddate']].sort_values('areasqkm').to_string(index=False))