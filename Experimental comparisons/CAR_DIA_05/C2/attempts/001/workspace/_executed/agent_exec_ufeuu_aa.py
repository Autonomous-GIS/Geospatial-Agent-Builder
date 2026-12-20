import os,subprocess
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run(['python',str(w/'analysis.py')],capture_output=True,text=True,timeout=180)
print(r.returncode,r.stdout)
