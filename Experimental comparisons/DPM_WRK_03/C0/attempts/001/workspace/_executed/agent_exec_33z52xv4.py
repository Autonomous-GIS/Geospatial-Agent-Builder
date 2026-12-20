import os
for f in ['hospitals.csv','counties.geojson']:
 p=os.path.join(os.environ['AGENT_DATA_DIR'],f)
 print('\n',f,os.path.getsize(p))
 with open(p, errors='replace') as x:
  for i in range(6):
   l=x.readline()
   if not l: break
   print(l[:1500])