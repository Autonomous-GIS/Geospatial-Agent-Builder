import os, subprocess, sys
p=subprocess.run([sys.executable,os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')],capture_output=True,text=True,timeout=180)
print('exit',p.returncode);print(p.stdout);print(p.stderr[:3000])