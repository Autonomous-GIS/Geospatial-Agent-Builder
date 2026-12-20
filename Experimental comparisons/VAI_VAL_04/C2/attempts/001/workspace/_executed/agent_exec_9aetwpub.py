import os, subprocess, pathlib
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
p=subprocess.run(['python',str(w/'analysis.py')],capture_output=True,text=True)
print('exit',p.returncode,'stdout',p.stdout,'stderr',p.stderr[:2000])