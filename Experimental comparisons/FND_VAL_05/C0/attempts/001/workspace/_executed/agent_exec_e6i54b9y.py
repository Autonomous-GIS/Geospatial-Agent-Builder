import pandas as pd, geopandas as gpd, os
D=os.environ['AGENT_DATA_DIR']
for f in ['hospitals.csv','acs_wa.csv']:
 df=pd.read_csv(os.path.join(D,f)); print('\n',f,df.shape,df.columns.tolist()); print(df.head(3).to_string(index=False))
g=gpd.read_file(os.path.join(D,'tracts_wa.gpkg')); print('\ntracts',g.shape,g.columns.tolist(),g.crs); print(g.head(2).drop(columns='geometry').to_string(index=False))
import json
j=json.load(open(os.path.join(D,'counties.geojson'))); print('county features',len(j.get('features',[])),j['features'][0]['properties'])