import os,csv
w=os.environ['AGENT_WORKSPACE']
for f in ['results.csv','analysis.py','decision_note.md']:
 p=os.path.join(w,f); print(f,os.path.getsize(p))
with open(os.path.join(w,'results.csv')) as x:
 rows=list(csv.DictReader(x))
print('rows',len(rows),'last',rows[-1])
print('county fips', [r['county_fips'] for r in rows[:-1]])
print('note word count',len(open(os.path.join(w,'decision_note.md')).read().split()))