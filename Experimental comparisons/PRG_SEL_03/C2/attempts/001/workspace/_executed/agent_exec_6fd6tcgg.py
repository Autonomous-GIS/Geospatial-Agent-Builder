import os,pathlib,subprocess,sys
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=subprocess.run([sys.executable,str(W/'analysis.py')],capture_output=True,text=True)
print('exit',p.returncode,'\n',p.stdout,'stderr',p.stderr[:1000])