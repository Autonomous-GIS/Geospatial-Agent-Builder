import geopandas as gpd,os
x=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'roads_wa.gpkg'),layer='roads',columns=['state_code','county_geoid'])
print(x.state_code.value_counts(dropna=False).to_dict(),x.county_geoid.isna().sum())