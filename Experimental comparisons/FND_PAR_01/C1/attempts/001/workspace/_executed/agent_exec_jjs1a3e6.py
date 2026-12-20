import os, pandas as pd, geopandas as gpd
base=os.environ['AGENT_DATA_DIR']
for f in os.listdir(base): print(f,os.path.getsize(os.path.join(base,f)))
h=pd.read_csv(base+'/hospitals.csv'); print('\nHospitals',h.shape,h.columns.tolist()); print(h.head().to_string())
c=gpd.read_file(base+'/counties.geojson'); print('\nCounties',c.shape,c.crs,c.columns.tolist()); print(c.head().to_string())
