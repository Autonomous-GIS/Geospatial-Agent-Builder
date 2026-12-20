import json,os,pathlib,csv
from shapely.geometry import shape,Point
p=pathlib.Path(os.environ['AGENT_DATA_DIR']); gj=json.load(open(p/'counties.geojson'))
print('crs',gj.get('crs'))
f=[x for x in gj['features'] if x['properties'].get('GEOID')=='04019']; print(len(f),[(x['properties'],x['geometry']['type']) for x in f])
if f:
 poly=shape(f[0]['geometry']); print(poly.bounds, poly.is_valid)
 rows=list(csv.DictReader(open(p/'hospitals.csv',newline='',encoding='utf-8-sig')))
 t=[r for r in rows if r['state']=='AZ' and r['county']=='Pima' and r['county_fips']=='04019' and r['status']=='OPEN']
 for r in t:
  pt=Point(float(r['longitude']),float(r['latitude'])); print(r['hospital_id'],poly.covers(pt),poly.distance(pt))
