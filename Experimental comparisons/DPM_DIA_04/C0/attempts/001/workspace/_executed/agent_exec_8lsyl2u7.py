import os, pathlib, ast, pandas as pd
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
ast.parse((w/'analysis.py').read_text())
df=pd.read_csv(w/'results.csv')
note=(w/'decision_note.md').read_text()
print('files',[(p.name,p.stat().st_size) for p in sorted(w.iterdir()) if p.name in {'results.csv','decision_note.md','analysis.py'}])
print('csv rows',len(df),'columns',df.columns.tolist(),'unique LINEARID',df.LINEARID.nunique(),'null IDs',df.LINEARID.isna().sum(),'LINEARID conflict flags',int(df.LINEARID_conflict_in_intersection.sum()),'source ID dup counts',df.linearid_count_in_source.value_counts().to_dict())
print('note words',len(note.split()),'source fids unique',df.source_fid.nunique())