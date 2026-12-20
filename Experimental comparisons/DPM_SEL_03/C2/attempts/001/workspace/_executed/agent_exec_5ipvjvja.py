from pathlib import Path
import os, pandas as pd, json, ast, hashlib
ws=Path(os.environ['AGENT_WORKSPACE'])
for name in ['analysis.py','decision_note.md','results.csv','skill_task_state.json']:
 p=ws/name
 print('\n',name,p.exists(),p.stat().st_size if p.exists() else None)
 if name=='analysis.py':
  ast.parse(p.read_text()); print('python syntax OK')
 if name=='decision_note.md': print('words',len(p.read_text().split()),'text:\n',p.read_text())
 if name=='results.csv':
  x=pd.read_csv(p)
  print('shape',x.shape,'columns',x.columns.tolist())
  print(x.groupby('comparison').agg(n=('source_row','size'), ids=('LINEARID','nunique'), clip_m=('county_clipped_length_m','sum'), full_m=('full_feature_length_m','sum')).to_string())
  print('nulls',x.isna().sum().to_dict(),'duplicate keys',x.source_row.duplicated().sum(),x.LINEARID.duplicated().sum())
 if name=='skill_task_state.json': print('task state parses',len(json.loads(p.read_text())))