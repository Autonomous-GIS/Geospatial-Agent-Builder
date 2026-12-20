import os,subprocess,sys
p=subprocess.run([sys.executable,os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')],capture_output=True,text=True,timeout=120)
print('rc',p.returncode); print(p.stderr); print(p.stdout[:6500])