import subprocess,os,pathlib,sys
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run([sys.executable,str(ws/'analysis.py')],capture_output=True,text=True)
print('status',r.returncode); print(r.stdout[:4000]); print('STDERR',r.stderr[:4000])