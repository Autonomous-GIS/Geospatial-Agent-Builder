import os, subprocess, sys
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
env=os.environ.copy()
r=subprocess.run([sys.executable,str(ws/'analysis.py')],cwd=ws,env=env,text=True,capture_output=True)
print('analysis exit',r.returncode,r.stdout,r.stderr[:2000])
t=subprocess.run([sys.executable,'-m','pytest','-q',str(ws/'test_analysis.py')],cwd=ws,env=env,text=True,capture_output=True)
print('tests exit',t.returncode,t.stdout,t.stderr[:2000])