import os,subprocess,sys,pathlib
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
p=subprocess.run([sys.executable,str(ws/'analysis.py')],capture_output=True,text=True,timeout=300,env=os.environ.copy())
print('exit',p.returncode,'stdout',p.stdout[-5000:],'stderr',p.stderr[-3000:])