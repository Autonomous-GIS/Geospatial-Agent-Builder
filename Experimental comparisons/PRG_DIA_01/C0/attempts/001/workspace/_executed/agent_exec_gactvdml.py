import subprocess,os,time
w=os.environ['AGENT_WORKSPACE']; p=subprocess.run(['python',os.path.join(w,'tiled_roads.py')],capture_output=True,text=True,timeout=300)
print('exit',p.returncode); print(p.stdout); print(p.stderr[-4000:])