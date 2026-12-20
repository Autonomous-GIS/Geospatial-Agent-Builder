import os, pandas as pd, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
path=os.path.join(D,'acs_tx.csv')
df=pd.read_csv(path,nrows=5)
print(df.columns.tolist()); print(df.to_string(index=False))
g=gpd.read_file(os.path.join(D,'tracts_tx.gpkg'))
print(g.shape, g.crs); print(g.columns.tolist()); print(g.head().drop(columns='geometry').to_string(index=False)); print(g.geom_type.value_counts())