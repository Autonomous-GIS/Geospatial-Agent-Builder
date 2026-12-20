import csv,os,pathlib,collections
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])/'hospitals.csv'; rows=list(csv.DictReader(open(p,newline='',encoding='utf-8-sig')))
print('AZ Pima',len([r for r in rows if r['state']=='AZ' and r['county']=='Pima']))
print(collections.Counter((r['county_fips'],r['status']) for r in rows if r['state']=='AZ' and r['county']=='Pima'))
# duplicates and coordinates
r=[x for x in rows if x['state']=='AZ' and x['county']=='Pima' and x['status']=='OPEN']
print('dup ids',len(r)-len(set(x['hospital_id'] for x in r)),'dup coords',len(r)-len(set((x['longitude'],x['latitude']) for x in r)))
print('counties boundary fips',collections.Counter(x['properties']['GEOID'][:2] for x in json.load(open(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson'))['features']))