import os,sys,subprocess
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
p=subprocess.run([sys.executable,str(ws/'build_brooklyn_facilities.py')],capture_output=True,text=True,env=os.environ.copy(),timeout=180)
print('return',p.returncode)
print('stdout',p.stdout[-5000:])
print('stderr',p.stderr[-4000:])