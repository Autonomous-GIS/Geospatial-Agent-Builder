from pathlib import Path
import os, pandas as pd, json
w=Path(os.environ['AGENT_WORKSPACE']); r=pd.read_csv(w/'results.csv')
assert len(r)==335 and r.groupby('scenario').GEOID.nunique().eq(67).all()
for name,g in r.groupby('scenario'):
 assert (g.eligible_facilities == g.facilities_with_recorded_beds + g.unknown_bed_facilities).all(),name
 assert (g.population_2024>0).all()
print('files',[(f.name,f.stat().st_size) for f in [w/'results.csv',w/'decision_note.md',w/'analysis.py']])
print('scenario totals',r.groupby('scenario').agg(records=('eligible_facilities','sum'),known_facilities=('facilities_with_recorded_beds','sum'),unknown_facilities=('unknown_bed_facilities','sum'),recorded_beds=('recorded_beds','sum')).to_string())
print('note words',len((w/'decision_note.md').read_text().split()))
print('task state artifacts',json.loads((w/'skill_task_state.json').read_text())['artifacts'])