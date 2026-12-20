import os, subprocess, sys
r=subprocess.run([sys.executable,os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')],capture_output=True,text=True)
print('exit',r.returncode);print(r.stdout);print(r.stderr)