import os, subprocess, sys, pathlib, time
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); t=time.time()
r=subprocess.run([sys.executable,str(w/'aggregate_roads.py')],capture_output=True,text=True,timeout=600)
print('status',r.returncode,'elapsed',time.time()-t,'stdout',r.stdout,'stderr',r.stderr[-3000:])
print([(p.name,p.stat().st_size) for p in w.iterdir() if p.is_file()])