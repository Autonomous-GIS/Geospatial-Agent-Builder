import geopandas as gpd, fiona, os
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR'])
print('gpd',gpd.__version__)
print('layers', fiona.listlayers(base/'roads_pa.gpkg'))
for lyr in fiona.listlayers(base/'roads_pa.gpkg'):
    with fiona.open(base/'roads_pa.gpkg',layer=lyr) as s:
        print(lyr, len(s), s.schema, s.crs)
c=gpd.read_file(base/'counties.geojson')
print('county fields', c.columns.tolist(), 'len',len(c), 'crs',c.crs)
print(c.head(2).drop(columns='geometry').to_string(index=False))
print(c[c.astype(str).apply(lambda col: col.str.contains('Centre',case=False,na=False)).any(axis=1)].drop(columns='geometry').to_string(index=False))