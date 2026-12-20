import os, pandas as pd, geopandas as gpd, subprocess, sys, json
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); data=Path(os.environ['AGENT_DATA_DIR'])
required=['results.csv','decision_note.md','analysis.py','test_analysis.py']
print('artifact_presence', {f:(ws/f).is_file() for f in required})
r=pd.read_csv(ws/'results.csv')
t=gpd.read_file(data/'tracts_wa.gpkg',layer='tracts')
k=t[t.GEOID.str.startswith('53033')]
print('csv_shape',r.shape,'unique',r.GEOID.nunique(),'same_geoid_set',set(r.GEOID)==set(k.GEOID),'all_distances_nonnegative',bool((r.distance_m>=0).all()),'unmatched',int(r.distance_m.isna().sum()),'units_column','distance_m' in r.columns)
note=(ws/'decision_note.md').read_text(); print('decision_note_words',len(note.split()),'<=400',len(note.split())<=400)
pr=subprocess.run([sys.executable,'-m','unittest','-v','test_analysis.py'],cwd=ws,capture_output=True,text=True)
print('tests_exit',pr.returncode,pr.stderr.splitlines()[-3:])
print('analysis_signature', (ws/'analysis.py').stat().st_size)
