import os, pandas as pd, rasterio, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
print(pd.read_csv(os.path.join(D,'epa_2024_interpolation_methods.csv')).to_string(index=False))
for f in [x for x in os.listdir(D) if x.endswith('.tif')]:
 with rasterio.open(os.path.join(D,f)) as r:
  print('\nRASTER',f, 'crs',r.crs,'bounds',r.bounds,'shape',r.height,r.width,'res',r.res,'nodata',r.nodata,'dtype',r.dtypes,'tags',r.tags())
  print('band tags',r.tags(1))
g=gpd.read_file(os.path.join(D,'epa_2024_training_sites.gpkg'))
print('\nLayers',gpd.list_layers(os.path.join(D,'epa_2024_training_sites.gpkg')))
print(g.head().to_string());print('CRS',g.crs,'shape',g.shape,'geom',g.geom_type.value_counts().to_dict(),'bounds',g.total_bounds,'columns',g.dtypes.to_dict())
print(g.describe(include='all').to_string())