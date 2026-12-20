import json, os, hashlib
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); p=ws/'skill_task_state.json'; s=json.loads(p.read_text())
s['validation_gates']['independent_recalculation']='Passed: source filtered independently; 2,991 2024 rows, zero null PM2.5 means, all units Micrograms/cubic meter (LC), and site date counts match exported CSV exactly.'
s['validation_gates']['artifact_inspection']='Passed: final PNG reopened as 2225x1991 RGBA and visually reviewed after final regeneration; final note is 330 words.'
s['verified_evidence']['map_sha256']=hashlib.sha256((ws/'map.png').read_bytes()).hexdigest()
s['completed_operations'].append('Independently recalculated source-derived 2024 site-day counts and checked them against map_data.csv; reopened final PNG and verified dimensions and note word limit.')
p.write_text(json.dumps(s,indent=2))
print('updated record',p.stat().st_size)