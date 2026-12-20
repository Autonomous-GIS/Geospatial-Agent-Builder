import os,json
ws=os.environ['AGENT_WORKSPACE']
p=os.path.join(ws,'decision_note.md')
s=open(p).read()
s=s.replace('Tract percentages use developed pixels / non-water valid pixels.','Tract percentages use developed pixels / non-water valid pixels; in the final difference row, that field is the tract-minus-county percentage-point difference.')
open(p,'w').write(s)
p=os.path.join(ws,'skill_task_state.json')
d=json.load(open(p))
d['completed_operations'].append('Independently re-rasterized each tract separately and recomputed all 41 tract statistics and direct-county totals; results matched CSV exactly.')
d['validation_gates']['independent_recheck']='Passed: independently computed 41 tract valid/land/developed counts and direct county counts match output exactly.'
open(p,'w').write(json.dumps(d,indent=2))
print('note words',len(s.split()),'task-state updated')