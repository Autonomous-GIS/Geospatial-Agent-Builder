import os,json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
p=w/'decision_note.md'
s=p.read_text().replace('No separate official county inventory table or independent road dataset was supplied. Thus the source-attributed measure is an input-field proxy, and this reconciliation checks spatial partition conservation—not the completeness, currency or correctness of the mapped roads or county boundaries. Compare the CSV with any official published inventory before treating these proxy differences as publication errors.','No separate official county inventory table or independent road dataset was supplied, and the input vintage is not stated. Thus the source-attributed measure is an input-field proxy, and this reconciliation checks spatial partition conservation—not the completeness, currency or correctness of the mapped roads or county boundaries. Compare the CSV with any official published inventory before treating these proxy differences as publication errors.')
p.write_text(s)
statep=w/'skill_task_state.json'; d=json.loads(statep.read_text())
d['unresolved_assumptions'].append('Input data vintage/date is not stated in the supplied files.')
statep.write_text(json.dumps(d,indent=2))
print('note word count',len(s.split()))