import os, subprocess, sys, pathlib, pandas as pd
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run([sys.executable,str(w/'analysis.py')],capture_output=True,text=True)
print(r.returncode,r.stdout,r.stderr[:2000])
print('files',[(p.name,p.stat().st_size) for p in w.iterdir() if p.name in ['results.csv','decision_note.md','analysis.py']])
print(pd.read_csv(w/'results.csv').to_string(index=False))
note=(w/'decision_note.md').read_text(); print('\nwords note:',len(note.split())); print(note)
