import os, subprocess, sys
w=os.environ['AGENT_WORKSPACE']; d=os.environ['AGENT_DATA_DIR']
r=subprocess.run([sys.executable,os.path.join(w,'align_study_rasters.py'),'--data-dir',d,'--output-dir',w],capture_output=True,text=True,timeout=180)
print('rc',r.returncode);print(r.stdout);print(r.stderr[-4000:])