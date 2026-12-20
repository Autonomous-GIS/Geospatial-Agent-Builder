import geopandas as gpd, pandas as pd, os
r=os.environ['AGENT_DATA_DIR']
g=gpd.read_file(r+'/tracts_az.gpkg'); d=pd.read_csv(r+'/acs_az.csv', nrows=5)
print('GDF',g.shape,g.crs,g.columns.tolist(),g.geom_type.value_counts().to_dict())
print(g.head(2).drop(columns='geometry').to_string())
print('CSV',d.columns.tolist());print(d.to_string(index=False))