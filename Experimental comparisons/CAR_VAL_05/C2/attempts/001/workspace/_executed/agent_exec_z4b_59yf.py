import subprocess,os,pathlib,sys
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); r=subprocess.run([sys.executable,str(ws/'analysis.py')],capture_output=True,text=True)
print('exit',r.returncode); print(r.stdout[:1800]); print('stderr',r.stderr[:800])
