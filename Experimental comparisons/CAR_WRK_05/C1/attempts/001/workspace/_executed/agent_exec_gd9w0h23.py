import os,json
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); p=W/'skill_task_state.json'; s=json.loads(p.read_text())
s['completed_operations'].append('Independently rechecked each CSV row against source by site_num/POC/support: counts and four-decimal means match; all selected units and coordinates are internally consistent. Confirmed all requested files exist and decision note is 263 words.')
s['validation_gates']['final_artifacts']='PASS: requested five deliverables exist in AGENT_WORKSPACE; maps opened and visually inspected; decision note is under 400 words.'
p.write_text(json.dumps(s,indent=2))
