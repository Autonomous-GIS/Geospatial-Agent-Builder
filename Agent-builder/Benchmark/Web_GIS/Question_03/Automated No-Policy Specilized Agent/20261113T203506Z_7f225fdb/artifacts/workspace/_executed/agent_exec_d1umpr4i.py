import geopandas as gpd, os
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
for fn in ['nta_brooklyn.gpkg','schools_brooklyn.gpkg']:
 p=root/fn
 import fiona
 print('\n',fn, fiona.listlayers(p))
 for layer in fiona.listlayers(p):
  g=gpd.read_file(p,layer=layer)
  print('layer',layer,'n',len(g),'crs',g.crs,'geom',g.geom_type.value_counts().to_dict(),'bounds',g.total_bounds.tolist())
  print('columns',list(g.columns))
  print(g.drop(columns='geometry').head(2).to_dict('records'))
