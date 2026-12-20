import os, subprocess, sys
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run([sys.executable,'-m','pytest','-q',str(w/'test_analysis.py')],cwd=w,text=True,capture_output=True)
print(r.stdout);print(r.stderr);print('returncode',r.returncode)
