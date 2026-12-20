import os, pathlib, subprocess, sys, pandas as pd, numpy as np
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
p=subprocess.run([sys.executable,str(w/'analysis.py')],capture_output=True,text=True)
print('exit',p.returncode,'stderr',p.stderr[:500])
r=pd.read_csv(w/'results.csv'); print(r[['method','numerator_below_poverty','denominator_poverty_universe','rate_percent','difference_from_aggregate_percentage_points']].to_string(index=False))
print('note words',len((w/'decision_note.md').read_text().split()))
print('files',[(x.name,x.stat().st_size) for x in [w/'results.csv',w/'decision_note.md',w/'analysis.py']])