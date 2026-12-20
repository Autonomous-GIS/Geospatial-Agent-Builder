import os, subprocess, sys
w=os.environ['AGENT_WORKSPACE']
r=subprocess.run([sys.executable,str(__import__('pathlib').Path(w)/'analysis.py')],capture_output=True,text=True)
print(r.returncode,r.stdout,r.stderr[:1000])