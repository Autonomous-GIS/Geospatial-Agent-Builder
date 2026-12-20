import os, pathlib, json, fiona, collections, math, textwrap, zipfile, shutil
from shapely.geometry import shape, mapping
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); APP=W/'brooklyn-webgis'; DATA=pathlib.Path(os.environ['AGENT_DATA_DIR']); (APP/'data').mkdir(parents=True,exist_ok=True)
# Load source features
poly_features=[]; school_features=[]
with fiona.open(DATA/'nta_brooklyn.gpkg') as src:
 for f in src:
  poly_features.append({'type':'Feature','id': f['properties'].get('nta2020'), 'geometry':mapping(shape(f['geometry'])), 'properties':dict(f['properties'])})
with fiona.open(DATA/'schools_brooklyn.gpkg') as src:
 for f in src:
  school_features.append({'type':'Feature','id':f['properties'].get('ATS'), 'geometry':mapping(shape(f['geometry'])), 'properties':dict(f['properties'])})
# Add explicit, derived count to each neighborhood while retaining source fields
poly_shapes=[shape(f['geometry']) for f in poly_features]
for pf,pg in zip(poly_features,poly_shapes):
 pf['properties']['school_record_count'] = sum(pg.covers(shape(sf['geometry'])) for sf in school_features)
for name,features in [('neighborhoods',poly_features),('schools',school_features)]:
 out={'type':'FeatureCollection','features':features}
 (APP/'data'/f'{name}.geojson').write_text(json.dumps(out,separators=(',',':'),ensure_ascii=False))
print('generated data sizes',[(p.name,p.stat().st_size) for p in (APP/'data').iterdir()])
