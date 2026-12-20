import os, subprocess,sys
p=os.path.join(os.environ['AGENT_WORKSPACE'],'align_study_rasters.py')
s=open(p).read().replace("'same_crs': ed.crs == ld.crs,","'same_crs': bool(ed.crs == ld.crs),").replace("'same_transform': ed.transform == ld.transform,","'same_transform': bool(ed.transform == ld.transform),")
open(p,'w').write(s)
r=subprocess.run([sys.executable,p,'--data-dir',os.environ['AGENT_DATA_DIR'],'--output-dir',os.environ['AGENT_WORKSPACE']],capture_output=True,text=True,timeout=180)
print('rc',r.returncode,r.stdout,r.stderr[-2000:])