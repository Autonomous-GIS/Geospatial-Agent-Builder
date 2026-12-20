import os,csv,py_compile
W=os.environ['AGENT_WORKSPACE']; py_compile.compile(os.path.join(W,'analysis.py'),doraise=True)
with open(os.path.join(W,'results.csv'),newline='') as f:
 rows=list(csv.DictReader(f))
print(len(rows), rows[0]['GEOID'], len(rows[0]['GEOID']), all(x['nearest_hospital_same']=='True' for x in rows))
print('note words',len(open(os.path.join(W,'decision_note.md')).read().split()))