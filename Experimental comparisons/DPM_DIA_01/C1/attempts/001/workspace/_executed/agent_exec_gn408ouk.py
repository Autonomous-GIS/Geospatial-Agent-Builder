import geopandas as gpd, os
cp=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
c=gpd.read_file(cp)
print(c.shape,c.crs,c.columns.tolist()); print(c.head().drop(columns='geometry').to_string(index=False)); print(c.geom_type.value_counts())