import os,json
from pathlib import Path
from PIL import Image
w=Path(os.environ['AGENT_WORKSPACE'])
for f in ['park_property_coverage_final.png','park_property_coverage_final.pdf','park_property_coverage_by_nta.csv','skill_task_state.json']:
 p=w/f; print(f,p.exists(),p.stat().st_size if p.exists() else None)
im=Image.open(w/'park_property_coverage_final.png'); print('image',im.format,im.size)
state=json.loads((w/'skill_task_state.json').read_text());print('gates',state['validation_gates']);print('outputs',state['artifacts']);print('updated limitations',state['assumptions_limitations'])