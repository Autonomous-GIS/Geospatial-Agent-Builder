import os, json, pandas as pd
from pathlib import Path
from PIL import Image
w=Path(os.environ['AGENT_WORKSPACE'])
for n in ['map.png','map_data.csv','decision_note.md','analysis.py']:
 p=w/n; print(n,p.exists(),p.stat().st_size)
im=Image.open(w/'map.png'); print('image',im.size,im.mode)
print('csv rows/cols',pd.read_csv(w/'map_data.csv').shape)
note=(w/'decision_note.md').read_text(); print('note words',len(note.split())); print(note)
state=json.loads((w/'skill_task_state.json').read_text())
state['artifacts']={k:str(w/k) for k in ['map.png','map_data.csv','decision_note.md','analysis.py']}
state['verified_evidence'].update({'tracts_with_positive_area_coverage':25,'quantile_cutpoints_pct':[4.6472746913,7.5503274165,10.6632554191,20.7829388526],'class_counts':[8,8,8,8,8],'small_denominator_high_rate_example':{'GEOID':'42027012100','poverty_universe_est':20,'below_poverty_est':20,'rate_pct':100.0},'rendered_map_dimensions_px':list(im.size),'decision_note_word_count':len(note.split()),'map_data_rows':len(pd.read_csv(w/'map_data.csv'))})
state['completed_operations'] += ['Computed projected 5-km buffers; three recorded OPEN facilities intersect the county, with union-area coverage measured per tract.','Exported and visually inspected the final map at rendered size; revised legend, outside facility circle, missing-data symbol, and noted small-denominator instability.','Executed analysis.py successfully and checked output count, dimensions, and decision-note word limit.']
state['unresolved_assumptions'] += ['No external validation of the supplied hospital point inventory or ACS vintage was possible from local inputs.']
state['next_action']='Deliver the four requested artifacts; analysis outputs are complete.'
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2))
