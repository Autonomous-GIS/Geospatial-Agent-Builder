import pandas as pd, geopandas as gpd, os
base=os.environ['AGENT_DATA_DIR']
f=pd.read_csv(base+'/acs_pa.csv'); print(f.shape); print(f.dtypes); print(f.head().to_string())
g=gpd.read_file(base+'/tracts_pa.gpkg'); print('\ngeo',g.shape, g.crs, g.columns.tolist()); print(g.head().to_string())