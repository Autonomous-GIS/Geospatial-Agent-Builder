import os, pandas as pd
D=os.environ['AGENT_DATA_DIR']
for f in ['acs_pa.csv','hospitals.csv']:
 p=os.path.join(D,f)
 df=pd.read_csv(p,nrows=5)
 print('\n',f,df.shape,df.columns.tolist());print(df.to_string(index=False))
import geopandas as gpd
p=os.path.join(D,'tracts_pa.gpkg'); print(gpd.list_layers(p)); g=gpd.read_file(p,rows=3);print(g.crs, g.columns.tolist());print(g.head().to_string())