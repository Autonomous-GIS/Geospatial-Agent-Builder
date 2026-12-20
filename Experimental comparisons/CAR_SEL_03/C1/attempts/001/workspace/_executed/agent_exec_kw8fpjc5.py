import os, pandas as pd
p=os.environ['AGENT_DATA_DIR']
df=pd.read_csv(p+'/acs_az.csv', nrows=5)
print(df.columns.tolist()); print(df.to_string(index=False))
import geopandas as gpd
f=gpd.read_file(p+'/tracts_az.gpkg', rows=3)
print(f.crs, f.columns.tolist()); print(f.drop(columns='geometry').to_string(index=False)); print(f.geometry.geom_type.value_counts())