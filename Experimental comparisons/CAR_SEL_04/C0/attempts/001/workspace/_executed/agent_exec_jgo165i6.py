import geopandas as gpd, pandas as pd, os
base=os.environ['AGENT_DATA_DIR']
print('roads')
r=gpd.read_file(base+'/roads_pa.gpkg'); print(r.shape, r.crs, r.columns.tolist()); print(r.head(3).to_string())
h=pd.read_csv(base+'/hospitals.csv'); print('\nhospitals',h.shape,h.columns.tolist()); print(h.head(5).to_string())
c=gpd.read_file(base+'/counties.geojson'); print('\ncounties',c.shape,c.crs,c.columns.tolist()); print(c.head(2).to_string())