from pathlib import Path
import os,csv
W=Path(os.environ['AGENT_WORKSPACE'])
for name in ['denominator_check.csv','decision_note.md','analysis.py']:
 p=W/name; print(name,p.stat().st_size)
print((W/'denominator_check.csv').read_text())
note=(W/'decision_note.md').read_text()
print('note words',len(note.split()))
print(note)
