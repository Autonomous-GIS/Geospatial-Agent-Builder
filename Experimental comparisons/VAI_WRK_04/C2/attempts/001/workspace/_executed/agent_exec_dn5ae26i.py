import os,py_compile,json,csv
ws=os.environ['AGENT_WORKSPACE']
py_compile.compile(os.path.join(ws,'analysis.py'),doraise=True)
for fn in ['tract_reconciliation.csv','decision_note.md','analysis.py','reconciliation_diagnostics.json','skill_task_state.json']:
 p=os.path.join(ws,fn);print(fn,os.path.getsize(p))
with open(os.path.join(ws,'tract_reconciliation.csv')) as f: rows=list(csv.DictReader(f))
print('records',len(rows),'tracts',sum(x['record_type']=='TRACT' for x in rows),'summary types',[x['record_type'] for x in rows[-4:]])
print('note words',len(open(os.path.join(ws,'decision_note.md')).read().split()))
print('decision note title',open(os.path.join(ws,'decision_note.md')).readline().strip())