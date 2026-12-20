import os,json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); f=w/'decision_note.md'
s=f.read_text().replace('10.31 km/1,000','10.30 km/1,000').replace('Jefferson has the lowest road km per 100 land km² (77)','Jefferson has the lowest road km per 100 land km² (76.4)').replace('12,231.9 km (4.42%)','12,600.6 km (4.55%)').replace('22.7% in Island County','22.9% in Island County')
f.write_text(s)
print(len(s.split()),'words')
stf=w/'skill_task_state.json';st=json.loads(stf.read_text())
st['verified_evidence'].update({'within-county canonical-geometry unique total km':264074.8209,'exact duplicate excess km':12600.5611,'exact duplicate excess percent':4.5543,'geometry dedup method':'Shapely normalized WKB within county to identify reversed-coordinate representations'})
st['operations_completed'][-1]='Exported final maps, comparison CSV, decision note and script; inspected both maps; canonicalized line geometry before duplicate sensitivity to capture reversed coordinate sequences.'
st['artifacts']=['original_map.png','revised_map.png','map_data.csv','decision_note.md','analysis.py','skill_task_state.json']
stf.write_text(json.dumps(st,indent=2))
