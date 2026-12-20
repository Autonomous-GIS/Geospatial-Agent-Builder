import geopandas as gpd, fiona, json, os
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR'])
print('gpkg layers',fiona.listlayers(base/'roads_wa.gpkg'))
for file in [base/'counties.geojson',base/'roads_wa.gpkg']:
    print('\n',file.name)
    if file.suffix=='.geojson':
        g=gpd.read_file(file, rows=3)
    else:
        layer=fiona.listlayers(file)[0]; g=gpd.read_file(file,layer=layer,rows=3)
    print('crs',g.crs,'cols',list(g.columns),'rows',len(g))
    print(g.drop(columns='geometry').head().to_string(index=False))
    print('geom',g.geometry.geom_type.value_counts().to_dict())