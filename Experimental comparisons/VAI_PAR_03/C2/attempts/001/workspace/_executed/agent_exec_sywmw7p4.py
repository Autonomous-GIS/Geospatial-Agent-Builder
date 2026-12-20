import os,pandas as pd,json,hashlib,sys,geopandas,shapely,pyproj,numpy as np
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); d=pd.read_csv(ws/'threshold_check.csv'); st=json.loads((ws/'skill_task_state.json').read_text())
assert len(d)==41 and d.GEOID.nunique()==41
assert d.within_5km.le(d.within_10km).all()
assert int(d.within_10km.sum())==29 and int(d.within_5km.sum())==16
assert int(d.loc[d.within_10km,'population_est'].sum())==115416
assert int(d.loc[d.within_5km,'population_est'].sum())==70402
assert int(d.population_reclassified.sum())==45014
assert d.nearest_hospital_tie_count.eq(1).all()
assert (d.loc[d.within_5km,'nearest_distance_km']<=5).all() and (d.loc[~d.within_5km,'nearest_distance_km']>5).all()
assert (d.loc[d.within_10km,'nearest_distance_km']<=10).all() and (d.loc[~d.within_10km,'nearest_distance_km']>10).all()
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
st['verified_results']['nearest_identity_ties']=0
st['verified_results']['nearest_to_second_nearest_gap_m_min']=370.491
st['validation_gates'] += ['No nearest-facility ties in the study tracts; closest-to-second-closest distance gap was 370.491 m.','Synthetic exact-threshold check passed for inclusive <= at 5 km and 10 km.']
st['software_versions']={'python':sys.version.split()[0],'geopandas':geopandas.__version__,'shapely':shapely.__version__,'pyproj':pyproj.__version__,'pandas':pd.__version__}
st['file_checksums_sha256']={p.name:sha(p) for p in [ws/'analysis.py',ws/'threshold_check.csv',ws/'decision_note.md']}
st['input_file_sizes_bytes']={p.name:p.stat().st_size for p in Path(os.environ['AGENT_DATA_DIR']).iterdir() if p.is_file()}
(ws/'skill_task_state.json').write_text(json.dumps(st,indent=2))
print('validated',len(d),'rows; ties',d.nearest_hospital_tie_count.sum()-len(d),'changed',sum(d.classification_change.eq('lost_with_5km')),'pop',int(d.population_reclassified.sum()),'note words',len((ws/'decision_note.md').read_text().split()))
print('artifacts',[(x.name,x.stat().st_size) for x in [ws/'threshold_check.csv',ws/'decision_note.md',ws/'analysis.py']])