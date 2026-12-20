import geopandas as gpd, os
root=os.environ['AGENT_DATA_DIR']
c=gpd.read_file(os.path.join(root,'counties.geojson'))
print(c.crs,len(c),c.columns.tolist()); print(c.head(2).to_string()); print(c.dtypes)
