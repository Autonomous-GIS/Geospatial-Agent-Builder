import os, subprocess, pathlib
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=subprocess.run(['python',str(ws/'analysis.py')],capture_output=True,text=True)
print('exit',p.returncode,'stdout',p.stdout,'stderr',p.stderr[:4000])