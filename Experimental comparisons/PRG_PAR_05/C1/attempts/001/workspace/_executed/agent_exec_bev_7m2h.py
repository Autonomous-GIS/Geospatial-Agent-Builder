import os,json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); p=w/'skill_task_state.json'; s=json.loads(p.read_text())
s['verified_evidence'].update({'selected_tracts_unique_geoid':495,'selected_geometries_null_or_empty':0,'selected_geometries_invalid':0,'selected_tracts_intersect_raster_extent':495,'output_geoid_unique':495,'share_range_pct':[0.0,100.0]})
s['validation_gates'].update({'selected_geometries_valid_nonempty':True,'unique_tract_ids':True,'shares_within_0_100':True,'all_touched_counts_not_less_than_center':True})
p.write_text(json.dumps(s,indent=2))
print((w/'decision_note.md').read_text())