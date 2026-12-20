import os,subprocess,sys
W=os.environ['AGENT_WORKSPACE']; D=os.environ['AGENT_DATA_DIR']
r=subprocess.run([sys.executable, W+'/analysis.py',D,W],capture_output=True,text=True,timeout=240)
print('exit',r.returncode,'out',r.stdout,'err',r.stderr[-4000:])