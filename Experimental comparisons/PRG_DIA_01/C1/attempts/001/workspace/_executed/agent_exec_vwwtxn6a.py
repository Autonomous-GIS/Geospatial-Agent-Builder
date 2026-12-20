import os, subprocess, sys, time
ws=os.environ['AGENT_WORKSPACE']; t=time.time(); r=subprocess.run([sys.executable,os.path.join(ws,'tiled_roads.py')],capture_output=True,text=True,timeout=600)
print('exit',r.returncode,'seconds',round(time.time()-t,2)); print(r.stdout[-1500:]); print(r.stderr[-3000:])