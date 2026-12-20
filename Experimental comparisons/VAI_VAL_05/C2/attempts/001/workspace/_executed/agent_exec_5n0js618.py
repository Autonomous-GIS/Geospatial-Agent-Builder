import os,json
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); p=W/'decision_note.md'; s=p.read_text()
s=s.replace('developed pixels comprise **25.1%** of King County, versus **79.3%** within 5-km and **66.0%** within 10-km site-buffer unions.', 'developed pixels comprise **25.1%** of King County, versus **83.8%** within the King County portions of 5-km buffers and **81.3%** within the King County portions of 10-km buffers.')
p.write_text(s)
# update factual record to distinguish buffer treatment and final outputs
sp=W/'skill_task_state.json'; state=json.loads(sp.read_text())
state['completed_operations'][-2] = 'Executed final analysis.py successfully; generated and range-checked results.csv (63 metrics). Population proximity uses site buffers against King County tract geographies; land-cover buffer fractions are clipped to King County.'
state['verified_evidence'] = [x for x in state['verified_evidence'] if 'developed-pixel fractions' not in x]
state['verified_evidence'].append('Developed raster fractions recalculated for site-buffer portions clipped to King County: 83.8% within 5 km and 81.3% within 10 km; county fraction 25.1%.')
sp.write_text(json.dumps(state,indent=2))
print('words',len(s.split()))
