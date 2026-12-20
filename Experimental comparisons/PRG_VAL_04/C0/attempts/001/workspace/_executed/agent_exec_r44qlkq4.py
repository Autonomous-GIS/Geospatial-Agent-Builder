import os, subprocess, sys, pathlib
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
env=os.environ.copy()
r=subprocess.run([sys.executable,str(w/'analysis.py')],env=env,text=True,capture_output=True)
print('exit',r.returncode); print(r.stdout); print(r.stderr)
print((w/'results.csv').read_text() if (w/'results.csv').exists() else 'missing csv')