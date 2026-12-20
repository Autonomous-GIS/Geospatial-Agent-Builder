import os,json
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); p=ws/'skill_task_state.json'
s=json.loads(p.read_text())
s['completed_operations'].append('Reconstructed IDW4 from supplied training monitors on the same grid as a cross-check; Candidate B did not reproduce IDW4 (MAE 0.721, RMSE 1.158 raster units over common valid cells), and the documented IDW4 raster itself is absent.')
s['unresolved_assumptions'].append('Candidate B GeoTIFF has no unit tag and no method-table row; its comparison is in raw raster values. Interpreting the +2 offset as µg/m³ assumes Candidate B uses the same intended concentration units as the documented IDW surface.')
s['validation_gates']['candidate_B_IDW4_equivalence_check']='failed: same-grid IDW4 reconstruction does not match Candidate B; documented IDW4 GeoTIFF unavailable'
p.write_text(json.dumps(s,indent=2))
print('updated record; IDW4 check MAE=0.721, RMSE=1.158 raster units; Candidate B units untagged and no method row')