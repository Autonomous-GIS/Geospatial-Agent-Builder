import os,subprocess
p=subprocess.run(['python',os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')],capture_output=True,text=True)
print(p.returncode,p.stdout,p.stderr[:2000])