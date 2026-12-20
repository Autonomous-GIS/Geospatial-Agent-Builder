import os, subprocess, sys
W=os.environ['AGENT_WORKSPACE']
r=subprocess.run([sys.executable,os.path.join(W,'analysis.py')],capture_output=True,text=True)
print('exit',r.returncode,r.stdout,r.stderr[-1000:])
print(open(os.path.join(W,'population_claim_check.csv')).read() if r.returncode==0 else '')