import os,pathlib,pandas as pd,json
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
for fn in ['regional_change.csv','comparison_support.csv','site_year_support.csv','workflow.md','skill_task_state.json']:
 p=w/fn; print('\n###',fn,'exists',p.exists(),'size',p.stat().st_size if p.exists() else None)
 if fn.endswith('.csv'):
  df=pd.read_csv(p); print('shape',df.shape,'columns',df.columns.tolist()); print(df.head(3).to_string(index=False))
 elif fn=='skill_task_state.json':
  x=json.loads(p.read_text());print('primary results',x['primary_results']);print('verified artifacts',x['verified_artifacts']);print('validation',x['validation'])
 else: print(p.read_text()[:1100])
