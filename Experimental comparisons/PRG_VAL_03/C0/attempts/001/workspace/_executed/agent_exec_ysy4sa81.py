import csv,os,json,collections
p=os.environ['AGENT_DATA_DIR']+'/hospitals.csv'
rows=list(csv.DictReader(open(p,encoding='utf-8-sig')))
print('rows',len(rows),'status',collections.Counter(r['status'] for r in rows),'states',len(set(r['state'] for r in rows)),collections.Counter(r['state'] for r in rows).most_common(10))
print('Pima records',sum(r['county_fips']=='04019' for r in rows))
# counties target
j=json.load(open(os.environ['AGENT_DATA_DIR']+'/counties.geojson'))
for ft in j['features']:
 if ft['properties'].get('GEOID')=='04019': print(ft['properties'],ft['geometry']['type'])
# nearby Arizona candidates perhaps points bbox
for r in rows:
 try: lat,lon=float(r['latitude']),float(r['longitude'])
 except: continue
 if 30<lat<36 and -115<lon<-108: print(r['hospital_id'],r['name'],r['county'],r['county_fips'],r['latitude'],r['longitude'],r['status'])