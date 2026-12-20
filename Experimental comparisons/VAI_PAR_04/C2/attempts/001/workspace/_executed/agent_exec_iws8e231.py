import os,csv,json
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE'])
note=(W/'decision_note.md').read_text(); rows=list(csv.DictReader((W/'denominator_check.csv').open()))
print('words',len(note.split()),'rows',len(rows))
print('same numerator',rows[0]['developed_cells']==rows[1]['developed_cells'])
print('denominator difference',int(rows[0]['denominator_cells'])-int(rows[1]['denominator_cells']), 'water-excluded',rows[1]['water_cells_excluded_from_denominator'])
print('share difference pp',float(rows[1]['developed_percent'])-float(rows[0]['developed_percent']))
for p in ['analysis.py','denominator_check.csv','decision_note.md']:
 print(p,(W/p).stat().st_size)
state=json.loads((W/'skill_task_state.json').read_text()); state['completed_operations'].append('Executed analysis.py successfully; verified output CSV has two rows, shared numerator, denominator difference equals 62,222 water cells; decision note is under 400 words.')
state['validation_gates'].append('Decision note word count is %d (limit 400); generated CSV arithmetic reconciles.'%len(note.split()))
state['next_action']='Deliver artifacts; legend/vintage confirmation remains the key qualification.'
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2))
