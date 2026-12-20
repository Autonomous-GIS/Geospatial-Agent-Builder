import os, subprocess, pathlib
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
p=subprocess.run(['python',str(ws/'tiled_roads.py')],capture_output=True,text=True,timeout=1200)
print('exit',p.returncode); print('stdout',p.stdout[-5000:]); print('stderr',p.stderr[-3000:])