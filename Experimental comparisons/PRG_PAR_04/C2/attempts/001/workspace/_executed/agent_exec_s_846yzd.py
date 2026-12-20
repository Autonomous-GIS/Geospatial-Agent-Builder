import subprocess,sys,pathlib,csv,json
w=pathlib.Path('/tmp/gis_run_6lqcvrmp/workspace')
r=subprocess.run([sys.executable,str(w/'analysis.py')],capture_output=True,text=True,timeout=240)
print('exit',r.returncode,'note_words',len((w/'decision_note.md').read_text().split()),'recommendation', 'practical choice here' in (w/'decision_note.md').read_text())
print('csv_rows',len(list(csv.DictReader((w/'results.csv').open()))))
print('artifact sizes',[(x,(w/x).stat().st_size) for x in ['results.csv','decision_note.md','analysis.py']])
print('state gates',json.loads((w/'skill_task_state.json').read_text())['validation_gates'])
print(r.stderr[-350:])