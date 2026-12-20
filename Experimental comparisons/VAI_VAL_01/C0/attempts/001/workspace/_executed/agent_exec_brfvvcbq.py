import pandas as pd, os, json
D=os.environ['AGENT_DATA_DIR']
for f in ['acs_fl.csv','pm25_daily.csv']:
 df=pd.read_csv(os.path.join(D,f),nrows=5)
 print('\n',f,df.columns.tolist()); print(df.to_string(index=False))
import geopandas as gpd
for f in ['counties.geojson','tracts_fl.gpkg']:
 g=gpd.read_file(os.path.join(D,f),rows=3) if f.endswith('geojson') else gpd.read_file(os.path.join(D,f),rows=3)
 print('\n',f,g.columns.tolist(),g.crs); print(g.drop(columns='geometry').to_string(index=False))