import os, subprocess, sys
p=subprocess.run([sys.executable,os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')],capture_output=True,text=True)
print(p.returncode,p.stdout,p.stderr[:3000])