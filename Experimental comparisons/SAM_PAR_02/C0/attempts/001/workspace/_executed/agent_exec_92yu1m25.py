import os, pandas as pd, geopandas as gpd
p=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(p+'/hospitals.csv'); print(h.shape,h.columns.tolist()); print(h.head().to_string()); print(h.dtypes)
c=gpd.read_file(p+'/counties.geojson'); print(c.shape,c.columns.tolist()); print(c.head().to_string()); print(c.crs);