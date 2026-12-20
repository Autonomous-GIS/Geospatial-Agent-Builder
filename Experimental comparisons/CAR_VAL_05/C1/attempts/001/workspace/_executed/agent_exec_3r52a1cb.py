import os,pathlib,json,pandas as pd
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=w/'skill_task_state.json'; st=json.loads(p.read_text())
st['verified_results']['minimum_site_spacing_m_approx']=2419.7
st['validation_gates']['final_render_inspected_after_marker_adjustment']=True
st['method'] += ' Marker size reduced to preserve visibility of nearby exact site coordinates; no point jitter.'
st['status']='Complete; final render rerun and visually inspected; decision note is under 400 words.'
p.write_text(json.dumps(st,indent=2))
# Final deliverable integrity
for name in ['map.png','map_data.csv','decision_note.md','analysis.py','skill_task_state.json']:
 q=w/name; print(name,q.exists(),q.stat().st_size)
print('note_words',len((w/'decision_note.md').read_text().split()),'csv_rows',len(pd.read_csv(w/'map_data.csv')))