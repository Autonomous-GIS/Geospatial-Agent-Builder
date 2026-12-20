import geopandas as gpd,os
D=os.environ['AGENT_DATA_DIR'];a=gpd.read_file(os.path.join(D,'watershed_boundary_a.gpkg'));b=gpd.read_file(os.path.join(D,'watershed_boundary_b.gpkg'))
for c in ['objectid','huc8','huc12','name','hutype','humod','tohuc','areasqkm','areaacres','loaddate','sourcedatadesc','source_layer']:
 print('\n',c, a[c].nunique(dropna=False), 'A/B equal by objectid?', a.set_index('objectid')[c].sort_index().equals(b.set_index('objectid')[c].sort_index()))
print(a[['objectid','huc8','huc12','name','hutype','humod','tohuc','areasqkm','areaacres','loaddate']].sort_values('areasqkm').to_string(index=False))
