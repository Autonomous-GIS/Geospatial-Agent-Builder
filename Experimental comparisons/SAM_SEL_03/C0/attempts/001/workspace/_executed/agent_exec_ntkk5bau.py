import os, csv
w=os.environ['AGENT_WORKSPACE']
for f in ['results.csv','decision_note.md','analysis.py']:
 p=os.path.join(w,f); print(f,os.path.getsize(p))
with open(os.path.join(w,'results.csv')) as fp:
 rows=list(csv.DictReader(fp)); print('rows',len(rows),'first GEOID',rows[0]['GEOID'],'highlight true',sum(x['no_internal_hospital_within_10km']=='True' for x in rows))
