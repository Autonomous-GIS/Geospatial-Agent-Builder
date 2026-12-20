import os, subprocess, sys
p=subprocess.run([sys.executable, os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')],capture_output=True,text=True)
print('exit',p.returncode,'stdout',p.stdout,'stderr',p.stderr)
