import os, subprocess, sys
p=subprocess.run([sys.executable,os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')],capture_output=True,text=True,timeout=200)
print('exit',p.returncode,'stdout\n',p.stdout,'stderr\n',p.stderr[:4000])