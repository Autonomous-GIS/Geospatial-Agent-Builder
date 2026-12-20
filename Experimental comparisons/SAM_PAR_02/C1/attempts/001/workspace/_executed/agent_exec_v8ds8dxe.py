import pandas as pd, geopandas as gpd, json, os
p=os.environ['AGENT_DATA_DIR']
df=pd.read_csv(p+'/hospitals.csv')
print(df.shape, df.columns.tolist()); print(df.head().to_string())
g=gpd.read_file(p+'/counties.geojson'); print(g.shape, g.columns.tolist(), g.crs); print(g.head().to_string()); print(g.geometry.geom_type.value_counts())