import pandas as pd, os, re, json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
note=(w/'decision_note.md').read_text(); df=pd.read_csv(w/'results.csv',dtype={'LINEARID':'string','county_geoid':'string'})
print('words',len(re.findall(r"\b[\w'-]+\b",note)))
print('csv rows',len(df),'issue counts',df.issue.value_counts().to_dict())
print('centre flags by issue',df.groupby('issue').intersects_centre.agg(['sum','count']).to_dict('index'))
print('unique source rows / dup',df.groupby('issue').source_read_row.nunique().to_dict())
print('sample center conflicts\n',df[df.intersects_centre].head(6)[['issue','group_id','source_read_row','LINEARID','FULLNAME','RTTYP','county_geoid','group_LINEARIDs']].to_string(index=False))
print('sample statewide repeat\n',df[df.issue.eq('repeated_LINEARID_in_source')].head(4)[['group_id','source_read_row','LINEARID','county_geoid','intersects_centre','note']].to_string(index=False))
# update factual task state
p=w/'skill_task_state.json'; state=json.loads(p.read_text())
state['verified_evidence']=[
 {'artifact':'analysis.py','description':'Reproducible audit script, reads supplied GeoPackage/GeoJSON; preserves raw LINEARID strings and writes both deliverables.'},
 {'artifact':'results.csv','description':'2,066 record-level conflict-register rows: 994 rows in 492 Centre exact-WKB coincidence groups with differing LINEARIDs; 1,072 rows in 536 repeated-LINEARID groups across full source.'},
 {'artifact':'decision_note.md','description':'Qualified decision; 8152 intersecting records, 8152 distinct non-null LINEARIDs; no repeated LINEARID in Centre subset; all repeated source-ID groups outside Centre and exact same geometry.'}
]
state['completed_operations'] += ['Read all 595,975 roads and exactly selected geometries intersecting Centre County in matching EPSG:4326.', 'Tested null/blank and duplicate LINEARID separately; checked exact WKB coincidence groups among target rows and duplicate LINEARID groups across full source.', 'Generated results.csv, decision_note.md, and reproducible analysis.py; re-read output CSV to validate row counts and scope flags.']
state['unresolved_assumptions'] += ['Exact WKB coincidence flags co-location only; whether same geometry with different LINEARIDs denotes duplicate or separate route/road features requires authoritative source semantics.', 'The reference county layer and road release vintage are unspecified; temporal/geographic validity and positional accuracy were not tested.']
state['validation_gates'] += ['Decision note word-count limit checked.', 'Conflict register row counts and Centre inclusion flags re-opened from output.']
state['next_action']='Deliver three requested artifacts and summarize qualified result.'
p.write_text(json.dumps(state,indent=2))
