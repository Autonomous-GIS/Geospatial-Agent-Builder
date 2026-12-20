import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'elevation_audit.md'
for i,line in enumerate(p.read_text().splitlines(),1):
 if 'Raster minimum' in line or 'Result' in line: print(i,line)
print('files')
for f in ['king_elevation.py','king_elevation_summary.json','elevation_audit.md','skill_task_state.json']:
 q=Path(os.environ['AGENT_WORKSPACE'])/f
 print(f,q.stat().st_size)