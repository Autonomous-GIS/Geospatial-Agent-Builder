import os, subprocess, sys
p=os.path.join(os.environ['AGENT_WORKSPACE'],'build_maricopa_roads_by_tract.py')
r=subprocess.run([sys.executable,p],capture_output=True,text=True,timeout=600)
print('exit',r.returncode,'\nstdout:\n',r.stdout,'\nstderr:\n',r.stderr[-4000:])