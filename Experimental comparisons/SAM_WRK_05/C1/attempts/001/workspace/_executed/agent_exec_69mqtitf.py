import os,subprocess,sys
p=subprocess.run([sys.executable,os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')],capture_output=True,text=True)
print(p.stdout);print('stderr:',p.stderr);print('exit',p.returncode)