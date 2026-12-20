import os, subprocess,sys
ws=os.environ['AGENT_WORKSPACE']; r=subprocess.run([sys.executable,ws+'/analysis.py'],capture_output=True,text=True)
print(r.returncode,r.stdout); print(r.stderr[-1000:])