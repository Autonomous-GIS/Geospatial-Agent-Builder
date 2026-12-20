import os,sys,subprocess
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); sys.path.insert(0,str(ws))
r=subprocess.run([sys.executable,'-m','pytest','-q',str(ws/'test_analysis.py')],cwd=ws,text=True,capture_output=True)
print(r.stdout); print(r.stderr); print('exit',r.returncode)
