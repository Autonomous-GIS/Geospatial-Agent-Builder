import geopandas as gpd,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_pa.gpkg')
print('gpd',gpd.__version__)
gdf=gpd.read_file(p, where="county_geoid = '42027'")
print(gdf.shape,gdf.crs); print(gdf.head()); print(gdf.RTTYP.value_counts(dropna=False).to_dict())