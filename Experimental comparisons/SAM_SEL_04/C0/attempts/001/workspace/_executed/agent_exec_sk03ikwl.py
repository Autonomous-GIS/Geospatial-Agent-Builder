import os, subprocess, pathlib
p=subprocess.run(['python',os.environ['AGENT_WORKSPACE']+'/analysis.py'],capture_output=True,text=True)
print('exit',p.returncode,'stdout',p.stdout,'stderr',p.stderr)
for f in ['results.csv','decision_note.md']:
 q=pathlib.Path(os.environ['AGENT_WORKSPACE'])/f
 print('\n',f,q.stat().st_size,'bytes'); print(q.read_text()[:5000])