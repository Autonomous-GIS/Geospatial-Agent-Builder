import os,json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); p=w/'decision_note.md'; s=p.read_text()
s=s.replace('The inputs have no descriptive product/date metadata; class meanings are inferred from their familiar coded scheme. Elevation has no declared vertical units;', 'The inputs have no descriptive product/date metadata; class meanings are inferred from their familiar coded scheme, and temporal alignment between layers cannot be verified. Elevation has no declared vertical units;')
p.write_text(s)
sp=w/'skill_task_state.json'; st=json.loads(sp.read_text()); st['unresolved_assumptions'].append('Input dates are not documented, so temporal alignment between terrain and land-cover layers cannot be verified.')
st['completed_operations'].append('Audited saved artifacts: checked result rows against their count denominators, coverage count equality, monotonic threshold counts, required outputs, and decision-note word limit.')
sp.write_text(json.dumps(st,indent=2)); print('words',len(s.split()))