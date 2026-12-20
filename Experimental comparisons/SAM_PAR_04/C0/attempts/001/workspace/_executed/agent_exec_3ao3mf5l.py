import os, subprocess, sys
W=os.environ['AGENT_WORKSPACE']
print([line for line in open(W+'/analysis.py') if 'replace' in line])
p=subprocess.run([sys.executable,W+'/analysis.py'],capture_output=True,text=True)
print('status',p.returncode,'out',p.stdout,'err',p.stderr[-1500:])