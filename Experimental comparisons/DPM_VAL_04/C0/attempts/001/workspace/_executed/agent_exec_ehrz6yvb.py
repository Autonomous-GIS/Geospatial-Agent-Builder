import os,csv
w=os.environ['AGENT_WORKSPACE']
for f in ['results.csv','decision_note.md','analysis.py']:
 p=os.path.join(w,f); print(f,os.path.getsize(p))
with open(w+'/results.csv',newline='') as h: rows=list(csv.DictReader(h))
tracts=[r for r in rows if r['record_type']=='tract']; sums={r['eligibility']:r for r in rows if r['record_type']=='summary'}
print('tract rows',len(tracts),'unique geoids',len({r['GEOID11'] for r in tracts}),'geoids widths',set(map(lambda r:len(r['GEOID11']),tracts)))
print('statuses', {s:sum(r['eligibility']==s for r in tracts) for s in ('eligible','excluded')})
print('summary', {k:(v['tract_count'],v['total_population_est'],v['land_area_m2']) for k,v in sums.items()})
print('note words',len(open(w+'/decision_note.md').read().split()))