import os,pathlib,subprocess,sys
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=subprocess.run([sys.executable,str(W/'analysis.py')],capture_output=True,text=True,timeout=180)
print(p.returncode,p.stdout,p.stderr[-1500:])
