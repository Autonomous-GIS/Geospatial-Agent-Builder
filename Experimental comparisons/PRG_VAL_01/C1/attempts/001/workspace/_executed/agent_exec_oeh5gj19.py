import os, pandas as pd, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
csv=os.path.join(D,'acs_pa.csv'); gpkg=os.path.join(D,'tracts_pa.gpkg')
print('CSV size',os.path.getsize(csv),'GPKG',os.path.getsize(gpkg))
print(pd.read_csv(csv,nrows=5).to_string())
print('CSV cols',pd.read_csv(csv,nrows=0).columns.tolist())
g=gpd.read_file(gpkg)
print('gdf shape',g.shape,'crs',g.crs,'geom',g.geom_type.value_counts().to_dict())
print('columns',g.columns.tolist()); print(g.head(3).to_string())
print('bounds',g.total_bounds)
print('versions',pd.__version__,gpd.__version__)