import os, subprocess, sys, csv
W=os.environ['AGENT_WORKSPACE']
r=subprocess.run([sys.executable,W+'/analysis.py'],capture_output=True,text=True)
print(r.returncode,r.stdout,r.stderr[:2000])
for f in ['results.csv','decision_note.md','analysis.py']:
 p=W+'/'+f; print(f,os.path.getsize(p))
if r.returncode==0:
 with open(W+'/results.csv') as f: rows=list(csv.DictReader(f))
 print('csv rows',len(rows),'summary',[(x['method'],x['developed_land_pct'],x['valid_cells'],x['developed_cells']) for x in rows if x['record_type']=='summary'])
 print('note word count',len(open(W+'/decision_note.md').read().split()))