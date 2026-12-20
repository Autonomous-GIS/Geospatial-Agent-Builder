import geopandas as gpd, pandas as pd, os, json, importlib.util
base=os.environ['AGENT_DATA_DIR']
df=pd.read_csv(base+'/acs_pa.csv')
g=gpd.read_file(base+'/tracts_pa.gpkg')
print('csv',df.shape,df.columns.tolist()); print(df.head(3).to_string(index=False))
print('geo',g.shape,g.columns.tolist(),g.crs); print(g.head(3).drop(columns='geometry').to_string(index=False)); print('geom',g.geom_type.value_counts().to_dict(),'valid',g.geometry.is_valid.sum())
for p in ['libpysal','esda','scipy','statsmodels']: print(p, bool(importlib.util.find_spec(p)))