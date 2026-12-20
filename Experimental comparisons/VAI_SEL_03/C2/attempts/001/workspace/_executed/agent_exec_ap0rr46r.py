import os,subprocess,pathlib
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run(['python',str(ws/'analysis.py')],capture_output=True,text=True,env=os.environ)
print('exit',r.returncode); print(r.stdout); print(r.stderr[:4000])