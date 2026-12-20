import os,subprocess,sys
W=os.environ['AGENT_WORKSPACE']; r=subprocess.run([sys.executable,os.path.join(W,'analysis.py')],capture_output=True,text=True,timeout=240)
print(r.returncode, r.stdout, r.stderr[-1500:])