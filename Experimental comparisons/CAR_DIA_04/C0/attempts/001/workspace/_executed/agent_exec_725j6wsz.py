import os, subprocess
p=subprocess.run(['python',os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')],capture_output=True,text=True)
print('exit',p.returncode);print(p.stdout);print(p.stderr[-3000:])