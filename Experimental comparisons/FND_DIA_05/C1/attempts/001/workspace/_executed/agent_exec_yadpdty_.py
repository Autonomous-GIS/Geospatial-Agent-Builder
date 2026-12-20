import os, subprocess, sys
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run([sys.executable,str(W/'analysis.py')],capture_output=True,text=True)
print('rc',r.returncode,'stdout',r.stdout,'stderr',r.stderr)
for n in ['results.csv','decision_note.md','analysis.py']:
 p=W/n; print(n,p.exists(),p.stat().st_size if p.exists() else None)
if (W/'results.csv').exists():
 import pandas as pd
 x=pd.read_csv(W/'results.csv'); print(x.shape,x.columns.tolist()); print(x[x.peak_rank.notna()][['county_name','peak_rank','typical_rank','pooled_site_day_rank','n_sites']].to_string(index=False))
print((W/'decision_note.md').read_text() if (W/'decision_note.md').exists() else '')