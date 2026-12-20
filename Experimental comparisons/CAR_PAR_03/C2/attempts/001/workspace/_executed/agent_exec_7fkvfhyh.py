import os,subprocess,sys,json
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); r=subprocess.run([sys.executable,str(ws/'analysis.py')],capture_output=True,text=True)
print(r.returncode,r.stdout,r.stderr[-1000:])