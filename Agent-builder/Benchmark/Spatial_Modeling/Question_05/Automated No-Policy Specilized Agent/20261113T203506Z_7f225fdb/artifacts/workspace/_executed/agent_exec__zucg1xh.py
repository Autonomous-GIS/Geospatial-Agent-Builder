import pandas as pd, os, json
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_model_validation.csv')
df=pd.read_csv(p)
print(df.shape); print(df.dtypes); print(df.to_string(index=False, max_rows=30))
try:
 import geopandas as gpd
 q=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_2024_eligible_monitors.gpkg')
 g=gpd.read_file(q)
 print('\nGEO',g.shape,g.crs); print(g.dtypes); print(g.head().to_string()); print(g.total_bounds)
except Exception as e: print('GEOERR',repr(e))