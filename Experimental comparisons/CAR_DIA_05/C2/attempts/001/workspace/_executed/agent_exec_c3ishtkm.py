import os,subprocess
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run(['python',str(w/'analysis.py')],capture_output=True,text=True,timeout=180)
print('exit',r.returncode);print(r.stdout);print(r.stderr[-4000:])
print([(p.name,p.stat().st_size) for p in w.iterdir() if p.is_file() and p.name in ['original_map.png','revised_map.png','map_data.csv','analysis.py']])