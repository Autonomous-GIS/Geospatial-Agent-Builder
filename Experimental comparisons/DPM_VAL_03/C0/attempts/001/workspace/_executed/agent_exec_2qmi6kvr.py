import os,csv,json,collections,importlib.util,pathlib
root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
rows=list(csv.DictReader(open(root/'hospitals.csv',newline='',encoding='utf-8-sig')))
print('rows',len(rows));
for c in ['state','county','county_fips','status']:
 print(c,collections.Counter(x[c] for x in rows).most_common(12))
target=[r for r in rows if r['state']=='AZ' and r['county']=='Pima' and r['status']=='OPEN']
print('target',len(target),'id unique',len(set(x['hospital_id'] for x in target)))
print('target rows')
for x in target: print({k:x[k] for k in ['hospital_id','name','county_fips','latitude','longitude','status']})
print('libs', {x:bool(importlib.util.find_spec(x)) for x in ['geopandas','shapely','fiona','pyproj','pandas']})