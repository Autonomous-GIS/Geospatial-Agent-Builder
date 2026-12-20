import os,sys,subprocess,pathlib,pandas as pd,json
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); dat=os.environ['AGENT_DATA_DIR']
r=subprocess.run([sys.executable,str(w/'analysis.py'),'--data-dir',dat,'--out-dir',str(w)],capture_output=True,text=True,timeout=240)
print('run',r.returncode,r.stdout.strip(),r.stderr.strip())
df=pd.read_csv(w/'results.csv',dtype={'GEOID':str}); print('csv rows',len(df),'tract',int((df.record_type=='tract').sum()),'tests',int((df.record_type=='global_test').sum()),'geoid width min/max',df.loc[df.record_type=='tract','GEOID'].str.len().min(),df.loc[df.record_type=='tract','GEOID'].str.len().max())
print('files',[(f.name,f.stat().st_size) for f in [w/'results.csv',w/'decision_note.md',w/'analysis.py']]); print('note word count',len((w/'decision_note.md').read_text().split()))
