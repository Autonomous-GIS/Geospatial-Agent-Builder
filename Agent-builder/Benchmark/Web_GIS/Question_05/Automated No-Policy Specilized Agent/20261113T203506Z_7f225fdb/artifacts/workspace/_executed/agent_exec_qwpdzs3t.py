import geopandas as gpd, os, json
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
for key,fn in [('parks','park_property_footprints_nyc.gpkg'),('schools','schools_brooklyn.gpkg'),('neighborhoods','nta_brooklyn.gpkg')]:
 g=gpd.read_file(os.path.join(D,fn)); obj=json.loads(g.to_json(drop_id=False,na='null',show_bbox=False,default=str))
 out=os.path.join(W,key+'.geojson')
 with open(out,'w',encoding='utf-8') as f: json.dump(obj,f,ensure_ascii=False,separators=(',',':'),default=str)
 print(key,len(obj['features']),os.path.getsize(out))