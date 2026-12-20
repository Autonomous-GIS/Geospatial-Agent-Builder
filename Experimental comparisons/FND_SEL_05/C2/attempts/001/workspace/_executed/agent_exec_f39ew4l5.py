import os,pandas as pd, geopandas as gpd
b=os.environ['AGENT_DATA_DIR']
for f in ['hospitals.csv','acs_wa.csv']:
 d=pd.read_csv(os.path.join(b,f)); print('\n',f,d.shape, d.dtypes.astype(str).to_dict()); print(d.head(3).to_string(index=False))
g=gpd.read_file(os.path.join(b,'tracts_wa.gpkg')); print('\ngpkg',g.shape,g.crs,list(g.columns)); print(g.head(2).drop(columns='geometry').to_string(index=False)); print('bounds',g.total_bounds)
