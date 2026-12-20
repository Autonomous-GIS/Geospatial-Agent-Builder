import os,json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); n=w/'decision_note.md'; text=n.read_text()
text=text.replace('The comparison includes all road features intersecting county tracts, including lines tagged to a neighboring county.', 'All line features in `roads_az.gpkg` intersecting county tracts were included, including features tagged to a neighboring county.')
n.write_text(text)
state=json.loads((w/'skill_task_state.json').read_text()); state['verified_evidence']['decision_note_words']=len(text.split()); (w/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('words',len(text.split()))
