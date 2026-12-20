import geopandas as gpd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'H02_regional.gpkg')
gdf=gpd.read_file(p)
print(gdf[gdf.name.str.contains('Pequea',case=False,na=False)][['fid','huc12','name','areaacres','areasqkm','noncontributingareaacres','states','hutype','humod']].to_string(index=False))
