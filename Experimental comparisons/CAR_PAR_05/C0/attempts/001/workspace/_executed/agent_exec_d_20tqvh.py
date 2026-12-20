import os, pandas as pd
p=os.environ['AGENT_DATA_DIR']
df=pd.read_csv(p+'/acs_wa.csv')
print(df.shape);print(df.columns.tolist());print(df.head().to_string());
import geopandas as gpd
g=gpd.read_file(p+'/tracts_wa.gpkg'); print(g.shape,g.crs,g.columns.tolist()); print(g.head().drop(columns='geometry').to_string()); print(g.geom_type.value_counts())