import geopandas as gpd, os
from pathlib import Path
for name in ['schools_brooklyn.gpkg','park_property_footprints_nyc.gpkg']:
 g=gpd.read_file(Path(os.environ['AGENT_DATA_DIR'])/name)
 print('\n',name,len(g),g.crs,g.geometry.geom_type.value_counts().to_dict(),g.total_bounds.tolist())
 print('columns',list(g.columns))
 if name.startswith('schools'):
  print(g.head(4).drop(columns='geometry').to_dict('records'))
 else:
  print('borough distinct',g.borough.value_counts(dropna=False).to_dict())
  print('classes',g['class'].value_counts(dropna=False).head(20).to_dict())
  print('semantics',g.park_data_semantics.value_counts(dropna=False).to_dict())
  print(g[['borough','signname','acres','class','typecategory','subcategory','address','zipcode','department','jurisdiction']].head(4).to_dict('records'))