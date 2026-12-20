import os,json
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'skill_task_state.json'
s=json.loads(p.read_text())
s['definitions']['primary_estimate']='2020 tract P1_001N population distributed uniformly over the projected full tract polygon area; exposed estimate is sum of tract population multiplied by flood-zone/tract intersection area divided by tract polygon area.'
s['unresolved_assumptions'].append('The tract polygons include water as well as land; no land-only population surface or water masks were supplied. This full-polygon area allocation can misstate exposure where tract population is spatially concentrated or flood polygons cover water.')
s['validation_gates'].append('Independent overlay-based recomputation matched per-tract intersection-loop totals exactly; sensitivity-only area contributes estimated 427.679 people under the same allocation rule.')
p.write_text(json.dumps(s,indent=2))
print('updated task record')