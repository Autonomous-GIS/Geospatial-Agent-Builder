import subprocess,sys,pathlib
w=pathlib.Path('/tmp/gis_run_6lqcvrmp/workspace')
r=subprocess.run([sys.executable,str(w/'analysis.py')],capture_output=True,text=True,timeout=240)
print('exit',r.returncode,'stderr',r.stderr[-500:]); print(r.stdout[-250:])
print('note words',len((w/'decision_note.md').read_text().split()))
print((w/'decision_note.md').read_text()[-900:])
for f in ['results.csv','decision_note.md','analysis.py','skill_task_state.json']:
 print(f,(w/f).stat().st_size)
