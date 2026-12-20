import os,json
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); p=W/'skill_task_state.json'
s=json.load(open(p))
s['validation_gates']['local_explorer_readback_and_no_external_dependencies']='pass for static/read-back checks: 120 embedded records, no external HTTP(S) resources, and script syntax parsed with GJS. Full browser runtime/interactions could not be tested because Firefox launcher requires an unavailable snap.'
s['unresolved_assumptions']=[x for x in s['unresolved_assumptions'] if 'no JS runtime' not in x]
if not any('browser runtime' in x.lower() for x in s['unresolved_assumptions']):
 s['unresolved_assumptions'].append('Browser-level interaction and assistive-technology testing were not available; syntax/static checks do not establish runtime accessibility or behavior.')
json.dump(s,open(p,'w'),indent=2)
print(s['validation_gates']['local_explorer_readback_and_no_external_dependencies'])