import os, subprocess, sys
W=os.environ['AGENT_WORKSPACE']
r=subprocess.run([sys.executable,W+'/analysis.py'],capture_output=True,text=True)
print('status',r.returncode,'out',r.stdout,'err',r.stderr[-3000:])
print([(f,os.path.getsize(W+'/'+f)) for f in os.listdir(W) if f in ['map.png','map_data.csv','analysis.py']])