import os,json,geopandas as gpd, numpy as np
from pathlib import Path
from shapely.geometry import shape
D=os.environ['AGENT_DATA_DIR'];W=Path(os.environ['AGENT_WORKSPACE'])
for key,fn in [('parks','park_property_footprints_nyc.gpkg'),('schools','schools_brooklyn.gpkg'),('neighborhoods','nta_brooklyn.gpkg')]:
 src=gpd.read_file(os.path.join(D,fn)); out=json.loads((W/f'{key}.geojson').read_text()); assert len(src)==len(out['features'])
 # verify all source property keys / geometries and representative/full attribute values via GeoJSON records indexed
 feat=out['features']; geom_bad=0; propkeys_bad=0
 for i,(r,f) in enumerate(zip(src.iterfeatures(),feat)):
  a=shape(r['geometry']); b=shape(f['geometry'])
  if not a.equals(b): geom_bad+=1
  if set(r['properties'])!=set(f['properties']): propkeys_bad+=1
 print(key,'records',len(feat),'all geometries exact topo?',geom_bad==0,'property-key mismatches',propkeys_bad,'valid output',sum(shape(x['geometry']).is_valid for x in feat),'bbox',src.total_bounds.tolist())
print('File sizes MB',[(p.name,round(p.stat().st_size/1e6,2)) for p in W.glob('*.geojson')])
