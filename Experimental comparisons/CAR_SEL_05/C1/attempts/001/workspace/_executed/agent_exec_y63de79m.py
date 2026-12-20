import os, pathlib, subprocess, sys
W=pathlib.Path(os.environ['AGENT_WORKSPACE'])
p=subprocess.run([sys.executable,str(W/'analysis.py')],capture_output=True,text=True,timeout=180)
print('exit',p.returncode); print(p.stdout); print(p.stderr[-3000:])
print('files',[(x.name,x.stat().st_size) for x in W.iterdir() if x.is_file() and x.name in ['analysis.py','map.png','map_data.csv','decision_note.md']])