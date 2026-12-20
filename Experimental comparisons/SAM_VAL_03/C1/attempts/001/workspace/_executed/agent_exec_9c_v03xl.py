import os, pandas as pd, geopandas as gpd, importlib.util
D=os.environ['AGENT_DATA_DIR']
csv=os.path.join(D,'acs_pa.csv'); gp=os.path.join(D,'tracts_pa.gpkg')
df=pd.read_csv(csv,nrows=5); print('csv cols',df.columns.tolist()); print(df.to_string(index=False));
print('geo layers',gpd.list_layers(gp)); g=gpd.read_file(gp, rows=5); print(g.columns.tolist(),g.crs); print(g.head().to_string());
for p in ['libpysal','esda','scipy','statsmodels']: print(p, bool(importlib.util.find_spec(p)))