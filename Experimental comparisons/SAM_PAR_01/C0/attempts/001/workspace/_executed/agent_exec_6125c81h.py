import os,pandas as pd, geopandas as gpd
base=os.environ['AGENT_DATA_DIR']
for f in ['acs_fl.csv','hospitals.csv']:
 p=os.path.join(base,f); df=pd.read_csv(p); print('\n',f,df.shape,df.columns.tolist());print(df.head(3).to_string(index=False))
g=gpd.read_file(os.path.join(base,'tracts_fl.gpkg'));print('\ntracts',g.shape,g.crs,g.columns.tolist());print(g.head(2).to_string())