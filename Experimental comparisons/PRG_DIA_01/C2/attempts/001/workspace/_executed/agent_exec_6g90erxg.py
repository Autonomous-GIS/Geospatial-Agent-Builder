import os, pathlib, json, importlib.metadata as md
from osgeo import ogr
base=pathlib.Path(os.environ['AGENT_DATA_DIR'])
print('libs', {x:(md.version(x) if x in {d.metadata['Name'].lower() for d in md.distributions()} else None) for x in ['geopandas','shapely','pyogrio','fiona','pyproj']})
ds=ogr.Open(str(base/'roads_az.gpkg'))
print('layers', ds.GetLayerCount())
for i in range(ds.GetLayerCount()):
 l=ds.GetLayerByIndex(i); print(l.GetName(),l.GetFeatureCount(),l.GetGeomType(),l.GetSpatialRef().GetAuthorityCode(None) if l.GetSpatialRef() else None, [(f.GetName(),f.GetTypeName()) for f in l.schema])
 l.ResetReading();
 for j,f in enumerate(l):
  if j<2: print('sample',f.items(),f.GetGeometryRef().GetGeometryName() if f.GetGeometryRef() else None)
  else: break
import geopandas as gpd
c=gpd.read_file(base/'counties.geojson')
print('counties',len(c),c.crs,c.columns.tolist(),c.geom_type.value_counts().to_dict())
print(c.head(1).drop(columns='geometry').to_dict('records'))
