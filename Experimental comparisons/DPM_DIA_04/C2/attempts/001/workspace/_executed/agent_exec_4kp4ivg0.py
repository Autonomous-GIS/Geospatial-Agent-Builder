import os, json, pandas as pd, re
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
for f in ['results.csv','decision_note.md','analysis.py']:
 p=w/f; print(f,p.exists(),p.stat().st_size)
n=(w/'decision_note.md').read_text(); print('words',len(re.findall(r"\b[\w'-]+\b",n)))
df=pd.read_csv(w/'results.csv',dtype=str)
print(df.groupby('issue').size().to_dict())
print('scope records in geom conflicts',df.query("issue == 'same_exact_geometry_multiple_LINEARIDs_in_centre'").intersects_centre.eq('True').sum())
print('scope records in repeated IDs',df.query("issue == 'repeated_LINEARID_in_source'").intersects_centre.eq('True').sum())
print('note first/last',n[:700], '\n---END---\n',n[-500:])