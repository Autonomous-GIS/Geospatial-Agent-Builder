from pathlib import Path
import os,pandas as pd,json
W=Path(os.environ['AGENT_WORKSPACE'])
print([p.name for p in W.iterdir() if p.name in ['results.csv','decision_note.md','analysis.py']])
print(pd.read_csv(W/'results.csv').to_string(index=False))
for ln in (W/'analysis.py').read_text().splitlines():
 if 'county_fips5' in ln: print(ln)
print('note words',len((W/'decision_note.md').read_text().split()))