import os,subprocess,sys
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'build_services.py'
r=subprocess.run([sys.executable,str(p)],capture_output=True,text=True,env=os.environ.copy())
print('exit',r.returncode); print(r.stdout); print(r.stderr[-3000:])