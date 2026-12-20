import os, pandas as pd, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
for fn in ['hospitals.csv','acs_pa.csv']:
 p=os.path.join(D,fn); df=pd.read_csv(p,nrows=8)
 print('\n',fn, 'size',os.path.getsize(p),'cols',pd.read_csv(p,nrows=0).columns.tolist())
 print(df.to_string(index=False))
print('\ngpkg')
p=os.path.join(D,'tracts_pa.gpkg')
print(gpd.list_layers(p))
g=gpd.read_file(p,rows=3)
print(g.crs, g.dtypes, g.to_string())