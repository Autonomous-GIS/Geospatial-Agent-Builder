from pathlib import Path
import os, pandas as pd, json
w=Path(os.environ['AGENT_WORKSPACE']); print('workspace',w)
for f in ['tract_proximity.csv','county_context.csv','method_note.md','skill_task_state.json']:
 p=w/f; print(f,p.exists(),p.stat().st_size if p.exists() else None)
d=pd.read_csv(w/'tract_proximity.csv'); c=pd.read_csv(w/'county_context.csv'); s=json.loads((w/'skill_task_state.json').read_text())
print('tract shape/columns',d.shape,d.columns.tolist()); print('unique ids',d.tract_geoid.nunique(),'nulls',d.isna().sum().to_dict()); print('distance bounds',d.nearest_hospital_dist_m.min(),d.nearest_hospital_dist_m.max(), 'unit conversion max abs',abs(d.nearest_hospital_dist_m/1000-d.nearest_hospital_dist_km).max()); print('status',d.nearest_hospital_status.value_counts().to_dict()); print('county',c.to_dict('records')); print('state valid gates',s.get('validation_gates'))
print((w/'method_note.md').read_text()[:1200])