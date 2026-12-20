import os, json, csv, struct
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE'])
for name in ['brooklyn_older_adult_share_replacement.png','brooklyn_older_adult_share_data.csv','skill_task_state.json']:
 p=W/name
 print(name, 'exists=',p.exists(),'bytes=',p.stat().st_size if p.exists() else None)
if (W/'brooklyn_older_adult_share_replacement.png').exists():
 with open(W/'brooklyn_older_adult_share_replacement.png','rb') as f:
  b=f.read(24)
 print('png signature',b[:8]==b'\x89PNG\r\n\x1a\n','dimensions',struct.unpack('>II',b[16:24]))
with open(W/'brooklyn_older_adult_share_data.csv',newline='') as f:
 rows=list(csv.DictReader(f))
print('CSV rows',len(rows),'columns',list(rows[0]),'nonnull shares',sum(r['age65_share_pct'] not in ('','None') for r in rows))
print('CSV leading row', {k:rows[0][k] for k in ['nta2020','ntaname','age65_count_estimate','total_population_estimate','age65_share_pct']})