import os, fiona, json, numpy as np, pandas as pd, shapely, pyproj, time
from shapely.geometry import shape
from shapely.ops import transform as ops_transform
from shapely.strtree import STRtree
from pyproj import Transformer
base=os.environ['AGENT_DATA_DIR']; roadpath=os.path.join(base,'roads_wa.gpkg')
features=[]
with fiona.open(roadpath,layer='roads') as src:
 for f in src:
  if f['properties']['county_geoid']=='53033':
   features.append((f.id, dict(f['properties']), shape(f['geometry'])))
print('loaded',len(features),'first id',features[0][0], 'geom length deg',features[0][2].length)
countydata=json.load(open(os.path.join(base,'counties.geojson')))
counties=[(f['properties']['GEOID'],f['properties']['NAME'],shape(f['geometry'])) for f in countydata['features']]
# project all to UTM 10N
tr=Transformer.from_crs('EPSG:4326','EPSG:32610',always_xy=True)
def project(g): return ops_transform(tr.transform,g)
king=next(project(g) for geoid,name,g in counties if geoid=='53033')
polys=[project(g) for _,_,g in counties]
tree=STRtree(polys)
