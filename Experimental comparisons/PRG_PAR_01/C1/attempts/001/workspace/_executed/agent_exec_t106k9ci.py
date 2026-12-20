import os,sys,subprocess
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); env=os.environ.copy(); env['PYTHONPATH']=str(w)
for cmd in ([sys.executable,'-m','unittest','-v','test_nearest.py'],[sys.executable,str(w/'nearest_hospital.py')]):
 r=subprocess.run(cmd,cwd=w,env=env,capture_output=True,text=True); print('CMD',cmd[1],r.returncode); print(r.stdout); print(r.stderr)
print((w/'king_nearest_hospital.csv').read_text().splitlines()[0]); print((w/'king_nearest_hospital.csv').read_text().splitlines()[1])