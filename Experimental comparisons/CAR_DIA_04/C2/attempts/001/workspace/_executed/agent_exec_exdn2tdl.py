import os, subprocess, pathlib
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run(['python',str(w/'analysis.py')],capture_output=True,text=True,env=os.environ.copy())
print('exit',r.returncode,'stdout\n',r.stdout,'stderr\n',r.stderr)
