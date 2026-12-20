import os, pathlib, subprocess, sys
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
p=subprocess.run([sys.executable,str(ws/'analysis.py')],capture_output=True,text=True)
print('exit',p.returncode);print(p.stdout);print(p.stderr)
if p.returncode: raise RuntimeError('analysis failed')