import os,subprocess,sys
p=os.path.join(os.environ['AGENT_WORKSPACE'],'aggregate_roads.py')
r=subprocess.run([sys.executable,p],text=True,capture_output=True,timeout=900)
print('exit',r.returncode,'stdout',r.stdout,'stderr',r.stderr[-3000:])