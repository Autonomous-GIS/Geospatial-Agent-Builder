import os, subprocess, sys
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run([sys.executable,str(ws/'analysis.py')],capture_output=True,text=True)
print('status',r.returncode,'stdout',r.stdout,'stderr',r.stderr[-3000:])
print([(p.name,p.stat().st_size) for p in ws.iterdir() if p.name in {'map.png','map_data.csv','analysis.py'}])