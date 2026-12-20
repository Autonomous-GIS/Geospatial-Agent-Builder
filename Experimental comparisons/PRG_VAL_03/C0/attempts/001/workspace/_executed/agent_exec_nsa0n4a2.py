import os,csv,json
D=os.environ['AGENT_DATA_DIR']
p=D+'/hospitals.csv'
with open(p,encoding='utf-8-sig') as f:
 r=csv.reader(f); print('header',next(r));
 for i,row in zip(range(5),r): print(row)
q=D+'/counties.geojson'
with open(q) as f: g=json.load(f)
print('geo type',g.get('type'),'features',len(g.get('features',[])))
for x in g.get('features',[])[:2]: print(x.get('properties'), x['geometry']['type'])
try:
 import geopandas, shapely, pyproj
 print('versions',geopandas.__version__,shapely.__version__,pyproj.__version__)
except Exception as e: print('geo imports error',repr(e))