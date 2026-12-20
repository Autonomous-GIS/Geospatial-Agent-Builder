import os, sys, subprocess
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); data=Path(os.environ['AGENT_DATA_DIR'])
env=os.environ.copy(); env['PYTHONPATH']=str(w)
r=subprocess.run([sys.executable,'-m','unittest','-v','test_nearest.py'],cwd=w,env=env,capture_output=True,text=True)
print('TESTS',r.returncode); print(r.stdout); print(r.stderr)
