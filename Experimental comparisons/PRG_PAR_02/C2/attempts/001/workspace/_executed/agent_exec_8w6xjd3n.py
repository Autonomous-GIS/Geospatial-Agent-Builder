import os, subprocess, pathlib, sys
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run([sys.executable,str(ws/'align_study_rasters.py')],capture_output=True,text=True)
print('exit',r.returncode,'stdout',r.stdout[-2500:],'stderr',r.stderr[-3500:])