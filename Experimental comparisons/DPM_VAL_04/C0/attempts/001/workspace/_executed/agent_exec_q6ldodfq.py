import pandas as pd, os, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
csv=pd.read_csv(os.path.join(D,'acs_az.csv'))
print(csv.shape, csv.columns.tolist()); print(csv.head().to_string())
g=gpd.read_file(os.path.join(D,'tracts_az.gpkg'))
print(g.shape,g.columns.tolist(),g.crs); print(g.head().drop(columns='geometry').to_string())