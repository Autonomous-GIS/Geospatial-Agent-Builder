# retrieve detailed examples from prior computation recompute quickly
import os,fiona,json
from shapely.geometry import shape
from shapely.ops import transform
from pyproj import Transformer
from shapely.strtree import STRtree
base=os.environ['AGENT_DATA_DIR']; rp=os.path.join(base,'roads_wa.gpkg')
cd=json.load(open(os.path.join(base,'counties.geojson'))); counties=[(x['properties']['GEOID'],x['properties']['NAME'],shape(x['geometry'])) for x in cd['features']]
tr=Transformer.from_crs(4326,32610,always_xy=True); proj=lambda g:transform(tr.transform,g)
polys=[proj(g) for _,_,g in counties]; tree=STRtree(polys); ki=next(i for i,x in enumerate(counties) if x[0]=='53033')
# match selected records by fid from earlier
wanted={'103263','103264','112957','112985','113067','113124','114518'}
with fiona.open(rp) as src:
 for f in src:
  if f.id in wanted:
   g=shape(f['geometry']); print('\n',f.id,dict(f['properties']), 'bounds',g.bounds,'wkt',g.wkt[:300])
   p=proj(g)
   print('projbounds',p.bounds, 'intersections',[(counties[int(i)][0],round(p.intersection(polys[int(i)]).length,1)) for i in tree.query(p)])