import os,csv
w=os.environ['AGENT_WORKSPACE']
for f in ['road_development_sensitivity.csv','methods.md']:
 p=os.path.join(w,f); print(f,os.path.exists(p),os.path.getsize(p))
with open(os.path.join(w,'road_development_sensitivity.csv')) as f:
 r=list(csv.DictReader(f)); print('rows',len(r),'geoids',[x['county_geoid'] for x in r], 'scales',[x['scale'] for x in r]);print('csv first',r[0])
