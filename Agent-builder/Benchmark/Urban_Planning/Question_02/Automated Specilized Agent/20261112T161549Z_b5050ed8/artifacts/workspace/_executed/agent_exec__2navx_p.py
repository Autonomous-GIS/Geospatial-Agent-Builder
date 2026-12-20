import os,json
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); s=json.loads((W/'skill_task_state.json').read_text())
s['verified_evidence'].append({'observation':'Supplied geography has 50 records labelled boroname=Bronx, including code QN0151 named Rikers Island; this record is retained in both scenarios and the NTA boundary layer. Confirm whether it belongs in a strictly BX-coded study frame.', 'source':'nta_bronx.gpkg'})
s['completed_operations'].append('Visually inspected the generated shift map: legible diverging colors and legend; map labels positive/negative shifts and scenario limitations.')
s['unresolved_assumptions'].append('Study extent follows the provided 50-row layer and its Bronx label; its QN0151 Rikers Island record is an inclusion ambiguity for a BX-coded-only definition.')
s['next_action']='Final response: state allocation sensitivity and key geographic shifts, explain the equal-rule special-use artifact, cite artifact paths, and limit interpretation to hypothetical allocation.'
(W/'skill_task_state.json').write_text(json.dumps(s,indent=2))
print('updated',W/'skill_task_state.json')