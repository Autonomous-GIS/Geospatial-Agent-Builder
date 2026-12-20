import os,subprocess,sys,pathlib
w=os.environ['AGENT_WORKSPACE']; r=subprocess.run([sys.executable,pathlib.Path(w)/'analysis.py'],capture_output=True,text=True,timeout=180)
print('exit',r.returncode); print(r.stdout); print(r.stderr[-3000:])