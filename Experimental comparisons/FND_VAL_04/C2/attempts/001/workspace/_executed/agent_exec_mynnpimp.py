import geopandas as gpd, os
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
for f,lyr in [('roads_wa.gpkg','roads'),('tracts_wa.gpkg','tracts'),('counties.geojson',None)]:
 g=gpd.read_file(root/f,layer=lyr, rows=3) if lyr else gpd.read_file(root/f, rows=3)
 print('\n',f,'crs=',g.crs,'columns=',list(g.columns),'sample rows=',len(g))
 print(g.drop(columns='geometry').to_dict('records'))
 print('geom',g.geom_type.tolist())
