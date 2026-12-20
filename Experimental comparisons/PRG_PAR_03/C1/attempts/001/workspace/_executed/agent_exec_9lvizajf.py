import os, subprocess, sys
ws=os.environ['AGENT_WORKSPACE']
r=subprocess.run([sys.executable,os.path.join(ws,'analysis.py'),os.environ['AGENT_DATA_DIR'],ws],capture_output=True,text=True)
print(r.returncode,r.stdout,r.stderr)
