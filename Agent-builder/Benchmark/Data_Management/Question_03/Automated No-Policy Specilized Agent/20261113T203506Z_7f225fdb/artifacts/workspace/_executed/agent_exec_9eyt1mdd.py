import os,json,pandas as pd
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE'])
q=json.loads((W/'qa_report.json').read_text())
q['source_nta2020_null_total']=186
q['source_nta2020_null_with_geometry']=38
q['outside_supplied_nta_with_source_nta_code']=9
q['overlay_interpretation']='The 47 outside_supplied_nta points include all 38 geometries with missing source nta2020; the remaining 9 carry a source NTA code. Therefore overlay categories overlap source-null QA counts.'
(W/'qa_report.json').write_text(json.dumps(q,indent=2,ensure_ascii=False))
df=pd.read_csv(W/'data_dictionary.csv')
df.loc[df.field=='nta_match_status','description']='Added comparison flag: match, mismatch, outside_supplied_nta, or no_geometry. Outside points include 38 with missing source nta2020; see QA report. Diagnostic only; source nta2020 is retained.'
df.to_csv(W/'data_dictionary.csv',index=False)
p=W/'README_brooklyn_facilities.md'
s=p.read_text().replace('47 points are not within any supplied polygon; among geometries with a point, 38 have missing source `nta2020`. The separate 148 NULL-geometry features are flagged `no_geometry`.','47 points are not within any supplied polygon; this includes all 38 geometries with missing source `nta2020` (the other 9 outside points have a source code). The separate 148 NULL-geometry features are flagged `no_geometry`.')
p.write_text(s)
state=json.loads((W/'skill_task_state.json').read_text())
state['completed_operations'].append('Clarified overlap between missing source NTA codes and outside-polygon overlay QA counts in documentation.')
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2,ensure_ascii=False))
print('updated')