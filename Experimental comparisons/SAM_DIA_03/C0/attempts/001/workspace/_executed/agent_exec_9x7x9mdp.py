import pandas as pd, os
p=os.environ['AGENT_DATA_DIR']
h=pd.read_csv(p+'/hospitals.csv'); print(h.shape, h.columns.tolist()); print(h.head(10).to_string(index=False)); print(h.dtypes)
import geopandas as gpd
tr=gpd.read_file(p+'/tracts_pa.gpkg'); print('tracts',tr.shape,tr.columns.tolist(),tr.crs); print(tr.head(3).to_string())
c=gpd.read_file(p+'/counties.geojson'); print('counties',c.shape,c.columns.tolist(),c.crs); print(c.head(2).to_string())