import os,pandas as pd,hashlib,json,geopandas,shapely,pyproj,sys
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); inp=Path(os.environ['AGENT_DATA_DIR'])
d=pd.read_csv(ws/'threshold_check.csv')
assert len(d)==41 and d.GEOID.nunique()==41
assert int(d.within_10km.sum())==29 and int(d.within_5km.sum())==16
assert d.loc[d.within_5km,'within_10km'].all()
assert int(d.population_est.sum())==158576
assert int(d.loc[d.classification_change.eq('lost_with_5km'),'population_est'].sum())==45014
assert (d.loc[d.within_10km,'nearest_distance_km']<=10).all()
assert (d.loc[~d.within_10km,'nearest_distance_km']>10).all()
assert (d.loc[d.within_5km,'nearest_distance_km']<=5).all()
assert (d.loc[~d.within_5km,'nearest_distance_km']>5).all()
state=json.loads((ws/'skill_task_state.json').read_text())
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1048576),b''): h.update(b)
 return h.hexdigest()
state['software_versions']={'python':sys.version.split()[0],'geopandas':geopandas.__version__,'shapely':shapely.__version__,'pyproj':pyproj.__version__,'pandas':pd.__version__}
state['file_checksums_sha256']={str(p.name):sha(p) for p in [ws/'analysis.py',ws/'threshold_check.csv',ws/'decision_note.md']}
state['input_file_sizes_bytes']={p.name:p.stat().st_size for p in inp.iterdir() if p.is_file()}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('VALID: rows, IDs, classes, threshold inequalities, population sums')
print('output files',[(p.name,p.stat().st_size) for p in [ws/'threshold_check.csv',ws/'decision_note.md',ws/'analysis.py',ws/'skill_task_state.json']])
print('word count',len((ws/'decision_note.md').read_text().split()))
print('header',pd.read_csv(ws/'threshold_check.csv',nrows=0).columns.tolist())
