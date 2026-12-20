import os,subprocess,pathlib
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run(['python',str(w/'analysis.py')],capture_output=True,text=True,env=os.environ.copy())
print('exit',r.returncode); print(r.stdout); print(r.stderr)
print('---csv---'); print((w/'association_checks.csv').read_text())
print('---note word count and text---'); note=(w/'decision_note.md').read_text(); print(len(note.split())); print(note)
