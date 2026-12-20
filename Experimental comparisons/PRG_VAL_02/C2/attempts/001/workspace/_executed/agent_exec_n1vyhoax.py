import os, pathlib, subprocess, sys
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
p=subprocess.run([sys.executable,str(ws/'compare_developed_area.py')],cwd=ws,text=True,capture_output=True,timeout=240)
print('exit',p.returncode,'stdout\n',p.stdout,'stderr\n',p.stderr)
