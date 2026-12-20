import os,subprocess
p=os.environ['AGENT_WORKSPACE']+'/analysis.py'
s=open(p).read().replace('scoped["included_beds"] = scoped["beds"].where(scoped["included_in_open_bed_total"], 0).fillna(0)', '''scoped["included_beds"] = scoped["beds"].where(scoped["included_in_open_bed_total"], 0)
# Preserve a blank for OPEN rows with unknown capacity; do not imply zero beds.
unknown_open = scoped["status"].astype(str).str.upper().eq("OPEN") & scoped["beds"].isna()
scoped.loc[unknown_open, "included_beds"] = float("nan")''')
open(p,'w').write(s)
r=subprocess.run(['python',p],capture_output=True,text=True);print(r.returncode,r.stdout,r.stderr)
from pathlib import Path
note=Path(os.environ['AGENT_WORKSPACE']+'/decision_note.md').read_text(); print('word count',len(note.split()));print(Path(os.environ['AGENT_WORKSPACE']+'/capacity_account.csv').read_text());print(note)
