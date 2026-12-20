from pathlib import Path
import geopandas as gpd, os
base=Path(os.environ['AGENT_DATA_DIR'])
for f in base.glob('*.gpkg'):
 print('\n',f.name)
 import fiona
 print(fiona.listlayers(f))
 for lyr in fiona.listlayers(f):
  g=gpd.read_file(f,layer=lyr)
  print('layer',lyr,'shape',g.shape,'crs',g.crs,'geom',g.geom_type.value_counts().to_dict())
  print('columns',list(g.columns))
  print(g.drop(columns='geometry').head(3).to_string(index=False))
  print('bounds',g.total_bounds)
