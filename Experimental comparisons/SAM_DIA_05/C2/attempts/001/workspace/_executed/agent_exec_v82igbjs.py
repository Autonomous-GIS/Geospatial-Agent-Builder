import os,subprocess
r=subprocess.run(['python',os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')],capture_output=True,text=True,timeout=300)
print('exit',r.returncode,'stderr',r.stderr[:2000]); print(r.stdout[:500])