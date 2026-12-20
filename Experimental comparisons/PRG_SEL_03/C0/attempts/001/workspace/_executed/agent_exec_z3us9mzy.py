import os,csv
w=os.environ['AGENT_WORKSPACE']
for f in ['analysis.py','decision_note.md','results.csv']:
 p=os.path.join(w,f); print(f,os.path.getsize(p))
with open(os.path.join(w,'results.csv'),newline='') as f:
 r=csv.DictReader(f); rows=list(r); print('n',len(rows),'columns',r.fieldnames,'all positive',all(float(x['within_county_length_m'])>0 for x in rows))