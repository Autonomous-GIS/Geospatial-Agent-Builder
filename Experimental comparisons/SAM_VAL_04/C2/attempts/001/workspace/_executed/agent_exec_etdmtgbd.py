from pathlib import Path
import os,json
W=Path(os.environ['AGENT_WORKSPACE'])
p=W/'decision_note.md'
s=p.read_text()
s=s.replace('The input files provide no explicit inventory as-of date or positional-accuracy specification.', 'The hospital CSV has no as-of/date field. The GeoPackage `last_change` value (2026-10-09T16:59:30.936Z) is container metadata, not a hospital-status date; no positional-accuracy specification is supplied.')
p.write_text(s)
print('word count',len(s.split()))
state=json.loads((W/'skill_task_state.json').read_text())
state['verified_evidence'].append('GeoPackage gpkg_contents metadata last_change is 2026-10-09T16:59:30.936Z; it is container-layer metadata, not an explicit hospital-status as-of date. Hospital CSV has no date/as-of field.')
state['completed_operations'].append('Audited GeoPackage metadata and tabular fields for temporal metadata; distinguished the container timestamp from facility inventory validity.')
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2)+'\n')
print('updated note and task record')