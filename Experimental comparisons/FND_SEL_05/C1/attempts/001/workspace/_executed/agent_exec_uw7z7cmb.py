import os,pandas as pd, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
for f in ['hospitals.csv','acs_wa.csv']:
 p=os.path.join(D,f); df=pd.read_csv(p,nrows=5); print('\n',f,os.path.getsize(p),df.columns.tolist(), '\n',df.to_string(index=False))
p=os.path.join(D,'tracts_wa.gpkg'); print('gpkg size',os.path.getsize(p)); g=gpd.read_file(p,rows=3); print(g.columns.tolist(),g.crs, g.to_string(index=False))
p=os.path.join(D,'counties.geojson'); c=gpd.read_file(p,rows=3); print('county',c.columns.tolist(),c.crs,c.to_string(index=False))