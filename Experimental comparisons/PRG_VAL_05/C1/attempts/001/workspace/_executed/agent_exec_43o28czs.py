from pathlib import Path
import os,json,pandas as pd
w=Path(os.environ['AGENT_WORKSPACE'])
for file in ['analysis.py','test_analysis.py','decision_note.md','diagnostics.json']:
 p=w/file
 print('\n---',file,'---')
 print(p.read_text()[:4500])
print('\nstate unresolved',json.loads((w/'skill_task_state.json').read_text())['unresolved_assumptions'])