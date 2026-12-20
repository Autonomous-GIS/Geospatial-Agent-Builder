import os,json
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE'])
p=W/'decision_note.md'; s=p.read_text().replace('Boundary-cell inclusion and classification accuracy were not independently assessed; figures describe mapped cells, not error-adjusted ground truth.','A boundary-rule sensitivity was tested as noted above; classification accuracy was not independently assessed. Figures describe mapped cells, not error-adjusted ground truth.')
p.write_text(s)
q=W/'skill_task_state.json'; state=json.loads(q.read_text())
state['verified_evidence'].update({'center_selected_cells':53686665,'nodata_cells_inside_county_excluded':7306,'valid_cell_coverage_percent':99.986391407,'all_touched_all_valid_percent':0.9975706059804774,'all_touched_nonwater_percent':0.9987323085938954})
state['completed_operations'].append('Audited mapped-cell coverage and tested all_touched boundary sensitivity; 7,306 center-selected cells are nodata (99.98639% valid coverage).')
state['validation_gates'].append('Nodata within the AOI is explicitly excluded and reported; center versus all-touched sensitivity is computed and reported.')
state['next_action']='Deliver outputs, conditional on confirmation of the missing product legend and vintage.'
q.write_text(json.dumps(state,indent=2))
print('note words',len(s.split()),'corrected last text',s[-240:])
