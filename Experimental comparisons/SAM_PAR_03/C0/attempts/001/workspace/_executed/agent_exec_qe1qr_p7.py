import os, subprocess, pathlib, pandas as pd
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run(['python',str(ws/'analysis.py')],capture_output=True,text=True,env=os.environ.copy())
print(r.returncode,r.stdout,r.stderr)
df=pd.read_csv(ws/'results.csv',dtype={'GEOID':str})
note=(ws/'decision_note.md').read_text()
print('files',[(f.name,f.stat().st_size) for f in [ws/'results.csv',ws/'decision_note.md',ws/'analysis.py']])
print('rows',len(df),'unique geoid',df.GEOID.nunique(),'zero-positive',int(df.zero_to_positive.sum()),'all output flags valid',((df.zero_to_positive==(df.open_hospitals_within_5km.eq(0)&df.open_hospitals_within_10km.gt(0))).all()),'words',len(note.split()))
print(note)