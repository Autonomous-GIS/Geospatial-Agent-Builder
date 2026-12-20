import json, os
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); p=W/'skill_task_state.json'
s=json.loads(p.read_text())
s['completed_operations'].append('Visually inspected the exported map; symbolization distinguishes parent HUC8, linked HUC12 units, outlet-containing HUC12, station, unit-union outline, and partial DEM footprint.')
s['validation_gates'][-1]='Visual map inspection passed; extent and legend distinguish the mapped unit aggregation from a station-specific watershed.'
s['next_action']='Report mapped-unit relationship, limitations on completeness, and artifacts.'
p.write_text(json.dumps(s,indent=2))
print('state updated',p.stat().st_size,'map', (W/'conestoga_hydrologic_units_assessment.png').stat().st_size)
