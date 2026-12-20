import os,subprocess
p=subprocess.run(['python',os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')],capture_output=True,text=True,timeout=180)
print('exit',p.returncode,'stdout',p.stdout,'stderr',p.stderr[-3000:])