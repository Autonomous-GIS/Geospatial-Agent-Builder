import json,os,pathlib,importlib.util
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson'; j=json.load(open(p)); print('crs',j.get('crs')); ar=[f for f in j['features'] if f['properties'].get('STATEFP')=='04']; print('Arizona features',len(ar)); print('Pima',[(f['properties'],f['geometry']['type']) for f in ar if f['properties'].get('NAME')=='Pima']);
for m in ['geopandas','shapely','matplotlib','pyproj']:
 try:
  x=__import__(m); print(m,x.__version__)
 except Exception as e: print(m,'NO',e)
