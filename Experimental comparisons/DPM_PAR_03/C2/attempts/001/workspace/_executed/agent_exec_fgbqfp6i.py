import os,subprocess,sys,json,pathlib
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=subprocess.run([sys.executable,str(w/'analysis.py')],capture_output=True,text=True)
print('exit',p.returncode,p.stdout,p.stderr[:2000])