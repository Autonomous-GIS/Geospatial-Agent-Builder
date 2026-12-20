import os, pandas as pd, json
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); r=pd.read_csv(ws/'results.csv')
print(r[r.group.eq('coverage') & r.measure.str.contains('inside|distinct monitoring|observed site-days')][['measure','county','value','units','detail']].to_string(index=False))
print('\nprimary sensitivities')
print(r[(r.group.isin(['sensitivity','paired-date']))][['measure','county','value','units','detail']].to_string(index=False))
print('\nsite rows and location checks')
print(r[r.group.isin(['site','location'])][['group','county','value','units','detail']].to_string(index=False))
print('note words',len((ws/'decision_note.md').read_text().split()))
