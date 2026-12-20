import os, subprocess, pathlib
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run(['python',str(ws/'analysis.py')],cwd=ws,text=True,capture_output=True)
print('exit',r.returncode); print(r.stdout); print(r.stderr[-4000:])