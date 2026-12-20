from pathlib import Path
import os,re,json
w=Path(os.environ['AGENT_WORKSPACE']); p=w/'decision_note.md'; s=p.read_text()
s=s.replace('Facility-source vintage/completeness is not supplied.\n', 'Facility-source vintage/completeness is not supplied. Spatial audit found two point-to-county-code conflicts: a 59-bed Special record (Union) and 154-bed General Acute record (Indian River). Results retain listed county codes, so local comparisons have added assignment uncertainty.\n')
count=len(re.findall(r"\b[\w’'-]+\b",s)); print(count)
p.write_text(s)
statefile=w/'skill_task_state.json'; state=json.loads(statefile.read_text())
state['verified_evidence'].append({'observation':'Point-in-polygon QA found two facility coordinate vs listed county-code conflicts: 59-bed Special in Union and 154-bed General Acute in Indian River; CSV retains listed county codes and flags mismatch counts.', 'artifact':'analysis.py; results.csv coordinate_county_mismatch_records'})
state['unresolved_assumptions'].append('Two facility coordinates do not fall inside the listed county polygon; listed county codes are retained for aggregation, so county comparisons may be affected.')
state['completed_operations'].append('Audited facility coordinates against assigned county polygons and flagged two source county-code conflicts without silently reassigning records.')
statefile.write_text(json.dumps(state,indent=2))
