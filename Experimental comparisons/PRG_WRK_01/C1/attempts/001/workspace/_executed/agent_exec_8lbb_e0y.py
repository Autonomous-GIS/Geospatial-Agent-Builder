import os, subprocess, pathlib, sys
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
env=os.environ.copy()
p=subprocess.run([sys.executable,str(ws/'poverty_pipeline.py')],cwd=ws,env=env,text=True,capture_output=True)
print('exit',p.returncode,'stdout',p.stdout,'stderr',p.stderr[-3000:])
