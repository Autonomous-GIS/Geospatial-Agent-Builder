import geopandas as gpd, os, json, datetime
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
os.makedirs(W,exist_ok=True)
files=[('parks','park_property_footprints_nyc.gpkg'),('schools','schools_brooklyn.gpkg'),('neighborhoods','nta_brooklyn.gpkg')]
for key,fn in files:
 g=gpd.read_file(os.path.join(D,fn))
 # Keep all source attributes and original geometry; serialize date-like values as ISO text.
 obj=json.loads(g.to_json(drop_id=False,na='null',show_bbox=False))
 out=os.path.join(W,key+'.geojson')
 with open(out,'w',encoding='utf-8') as f: json.dump(obj,f,ensure_ascii=False,separators=(',',':'))
 print(key, len(obj['features']), os.path.getsize(out))
