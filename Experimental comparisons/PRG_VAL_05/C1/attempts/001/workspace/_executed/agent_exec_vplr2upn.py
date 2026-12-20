import os, subprocess, sys, time, json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); t=time.time()
r=subprocess.run([sys.executable,str(w/'analysis.py')],cwd=w,capture_output=True,text=True,timeout=600)
print('analysis_exit',r.returncode,'elapsed',round(time.time()-t,1)); print(r.stdout); print(r.stderr[-1000:])
test=subprocess.run([sys.executable,'-m','pytest','-q',str(w/'test_analysis.py')],cwd=w,capture_output=True,text=True)
print('tests_exit',test.returncode,test.stdout,test.stderr)