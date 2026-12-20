import os, pathlib, subprocess, sys
W=pathlib.Path(os.environ['AGENT_WORKSPACE'])
p=subprocess.run([sys.executable,str(W/'analysis.py')],capture_output=True,text=True)
print('exit',p.returncode); print(p.stdout[:4000]); print('stderr',p.stderr[:1500])