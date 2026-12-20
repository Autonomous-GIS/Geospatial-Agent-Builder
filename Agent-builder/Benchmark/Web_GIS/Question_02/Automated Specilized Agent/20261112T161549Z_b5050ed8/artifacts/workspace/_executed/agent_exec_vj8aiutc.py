import geopandas as gpd, os, json
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR'])
for f in base.glob('*.gpkg'):
 print('\nFILE',f.name, gpd.list_layers(f))
 for layer in gpd.list_layers(f).name:
  g=gpd.read_file(f,layer=layer)
  print('layer',layer,'n',len(g),'crs',g.crs,'geom',g.geom_type.value_counts().to_dict(),'cols',list(g.columns))
  print(g.head(2).drop(columns='geometry').to_dict('records'))
  print('bounds',g.total_bounds)
