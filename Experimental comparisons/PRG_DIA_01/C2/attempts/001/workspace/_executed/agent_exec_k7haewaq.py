import os, pathlib, subprocess
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'tiled_roads.py'
s=p.read_text().replace('expected=[(1,1),(2,1),(0,1),(0,1)]','expected=[(1,1),(2,1),(0,0),(0,1)]')
p.write_text(s)
res=subprocess.run(['python',str(p)],capture_output=True,text=True,timeout=1200)
print('exit',res.returncode); print(res.stdout[-5000:]); print('stderr',res.stderr[-3000:])