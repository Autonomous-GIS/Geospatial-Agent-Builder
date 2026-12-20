import os,sys,subprocess,json
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run([sys.executable,str(ws/'analysis.py'),'--input-dir',os.environ['AGENT_DATA_DIR'],'--output',str(ws/'results.csv'),'--summary',str(ws/'run_summary.json')],cwd=ws,capture_output=True,text=True)
print(r.stdout); print(r.stderr); print('exit',r.returncode)
