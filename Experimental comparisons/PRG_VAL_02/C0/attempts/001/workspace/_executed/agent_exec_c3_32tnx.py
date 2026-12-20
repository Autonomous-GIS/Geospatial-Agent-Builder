import os, subprocess, sys
ws=os.environ['AGENT_WORKSPACE']; data=os.environ['AGENT_DATA_DIR']
p=subprocess.run([sys.executable,ws+'/compare_developed_area.py','--data-dir',data,'--output-dir',ws],capture_output=True,text=True)
print('exit',p.returncode,'out',p.stdout,'err',p.stderr)
