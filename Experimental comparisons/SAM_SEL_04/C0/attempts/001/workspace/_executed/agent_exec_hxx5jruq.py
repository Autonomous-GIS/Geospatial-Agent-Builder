import os, subprocess, pathlib
w=os.environ['AGENT_WORKSPACE']; p=subprocess.run(['python',w+'/analysis.py'],capture_output=True,text=True)
print('exit',p.returncode,'stdout',p.stdout,'stderr',p.stderr)
for f in ['results.csv','decision_note.md']:
 q=pathlib.Path(w)/f; print('\n',f,q.stat().st_size,'bytes'); print(q.read_text()[:5000])