import os,pathlib,subprocess,hashlib,pandas as pd,json
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); paths=['results.csv','analysis.py','decision_note.md','skill_task_state.json']
for f in paths:
 p=w/f; print(f,'exists',p.is_file(),'bytes',p.stat().st_size if p.exists() else None)
before=hashlib.sha256((w/'results.csv').read_bytes()).hexdigest()
r=subprocess.run(['python',str(w/'analysis.py')],capture_output=True,text=True,env=os.environ.copy())
after=hashlib.sha256((w/'results.csv').read_bytes()).hexdigest()
df=pd.read_csv(w/'results.csv')
print('run exit',r.returncode,'stdout',r.stdout.strip(),'repeatable',before==after)
print('rows',len(df),'unique ids',df.GEOID.nunique(),'qualifying',df.at_or_above_p75.sum(),'grouped qualifying',df.group_id.notna().sum(),'priority rows',df.recommended_for_field_review.sum())
print('groups',df[df.group_id.notna()].groupby('group_id').agg(n=('GEOID','size'),population=('total_population_est','sum')).to_dict('index'))
print('note words',len((w/'decision_note.md').read_text().split()))
print('undefined',df[df.poverty_rate.isna()].GEOID.tolist())
print('priority ids',df[df.recommended_for_field_review].GEOID.tolist())