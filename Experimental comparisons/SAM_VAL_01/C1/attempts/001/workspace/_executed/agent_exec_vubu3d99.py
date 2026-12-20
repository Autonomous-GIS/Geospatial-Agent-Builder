import os, pandas as pd
p=os.environ['AGENT_DATA_DIR']
df=pd.read_csv(os.path.join(p,'acs_wa.csv'), nrows=5)
print('csv cols',list(df.columns)); print(df.to_string(index=False))
print('csv size',os.path.getsize(os.path.join(p,'acs_wa.csv')))
try:
 import geopandas as gpd
 gp=gpd.read_file(os.path.join(p,'tracts_wa.gpkg'), rows=5)
 print('gpkg columns',list(gp.columns),'crs',gp.crs)
 print(gp.drop(columns='geometry').to_string(index=False))
 print('geom',gp.geometry.geom_type.tolist())
except Exception as e: print(type(e),e)