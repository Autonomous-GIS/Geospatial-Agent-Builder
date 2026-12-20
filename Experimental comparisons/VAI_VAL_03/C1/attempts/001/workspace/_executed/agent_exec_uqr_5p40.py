import pandas as pd, os, geopandas as gpd
base=os.environ['AGENT_DATA_DIR']
for f in ['hospitals.csv','acs_wa.csv']:
 p=os.path.join(base,f); d=pd.read_csv(p,nrows=5); print('\n',f, d.columns.tolist()); print(d.to_string(index=False))
print('tracts reading')
g=gpd.read_file(os.path.join(base,'tracts_wa.gpkg')); print(g.shape,g.crs,g.columns.tolist(),g.geom_type.value_counts().to_dict()); print(g.drop(columns='geometry').head().to_string(index=False))