import os,csv,json,subprocess,sys
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE'])
for n in ('results.csv','decision_note.md','analysis.py'):
 p=W/n; print(n,p.exists(),p.stat().st_size if p.exists() else None)
rows=list(csv.DictReader(open(W/'results.csv')))
print('rows',len(rows),'groups',[r['group'] for r in rows])
for r in rows: print(r['group'],r['cell_count'],r['developed_cell_count'],r['developed_share_pct'])
note=(W/'decision_note.md').read_text(); print('note words',len(note.split()))
# validate records quantitatively
near,far=rows
assert int(near['cell_count'])+int(far['cell_count'])==int(near['valid_county_cell_count'])
assert int(near['developed_cell_count'])+int(far['developed_cell_count'])==211365+75417
assert float(near['developed_share'])>float(far['developed_share'])
assert len(note.split())<=400
print('audit assertions passed')
