import os,subprocess,sys,pathlib,csv
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=subprocess.run([sys.executable,str(ws/'analysis.py')],capture_output=True,text=True)
print(p.returncode,p.stdout,p.stderr)
if p.returncode: raise RuntimeError('analysis failed')
rs=list(csv.DictReader(open(ws/'validation.csv',encoding='utf-8')))
print('first/last input line',rs[0]['source_csv_line'],rs[-1]['source_csv_line'])
print('note:',(ws/'decision_note.md').read_text().splitlines()[7])