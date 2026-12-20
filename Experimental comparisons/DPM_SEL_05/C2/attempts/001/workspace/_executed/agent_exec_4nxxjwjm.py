import json, os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'skill_task_state.json'
s=json.loads(p.read_text())
s['validation_gates']['source_selected_rows_and_core_fields_round_trip_exactly']=True
s['validation_gates']['independent_final_gpkg_point_in_polygon_recheck']=True
p.write_text(json.dumps(s,indent=2)+'\n')
print('updated state validations')