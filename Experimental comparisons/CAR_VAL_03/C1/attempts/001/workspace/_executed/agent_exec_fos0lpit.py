import os,subprocess,sys
w=os.environ['AGENT_WORKSPACE']; r=subprocess.run([sys.executable,w+'/analysis.py'],capture_output=True,text=True)
print(r.returncode,r.stdout,r.stderr[:500])
from pathlib import Path
for name in ['map.png','map_data.csv','decision_note.md','analysis.py']:
 p=Path(w)/name; print(name,p.stat().st_size)
