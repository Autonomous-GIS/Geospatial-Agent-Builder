import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'align_study_rasters.py');s=open(p).read().replace("checks['compatible'] = all(checks['pixel_alignment'].values()) and common.any()","checks['compatible'] = bool(all(checks['pixel_alignment'].values()) and common.any())")
open(p,'w').write(s)
import subprocess,sys
r=subprocess.run([sys.executable,p,'--data-dir',os.environ['AGENT_DATA_DIR'],'--output-dir',os.environ['AGENT_WORKSPACE']],capture_output=True,text=True,timeout=180)
print('rc',r.returncode,r.stdout,r.stderr[-2000:])