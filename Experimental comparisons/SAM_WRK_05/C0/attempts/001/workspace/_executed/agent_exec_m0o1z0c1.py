import pandas as pd, os, geopandas as gpd
for f in ['hospitals.csv','acs_az.csv']:
 d=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],f),nrows=2); print(f, d.columns.tolist()); print(d.to_dict('records'))
g=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_az.gpkg')); print('N',len(g),'counties',g.COUNTYFP.value_counts().to_dict())