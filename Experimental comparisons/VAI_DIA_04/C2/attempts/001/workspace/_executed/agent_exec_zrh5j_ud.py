import os, subprocess, pathlib
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run(['python',str(ws/'analysis.py')],capture_output=True,text=True)
print('exit',r.returncode);print(r.stdout);print(r.stderr[:3000])
for f in ['road_length_diagnosis.csv','decision_note.md']:
 p=ws/f; print(f,p.exists(),p.stat().st_size if p.exists() else None)
 if p.exists() and f.endswith('.md'): print('wordcount',len(p.read_text().split()))
