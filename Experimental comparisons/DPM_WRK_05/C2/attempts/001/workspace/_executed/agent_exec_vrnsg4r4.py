from pathlib import Path
import os,subprocess,sys,json,geopandas as gpd,pandas as pd,re
W=Path(os.environ['AGENT_WORKSPACE'])
p=subprocess.run([sys.executable,str(W/'analysis.py')],capture_output=True,text=True,timeout=300,env=os.environ.copy())
print('rerun',p.returncode,p.stderr[-500:]); print(p.stdout[:700])
# structural validation after final execution
csv=pd.read_csv(W/'county_roads.csv',dtype={'GEOID':str}); gp=gpd.read_file(W/'county_roads.gpkg',layer='county_roads')
print('csv rows/unique/missing',len(csv),csv.GEOID.nunique(),int(csv.isna().sum().sum()),'gpkg rows/crs/valid',len(gp),gp.crs, bool(gp.geometry.is_valid.all()))
print('gpkg/csv max road length delta',float((csv.set_index('GEOID').road_length_km-gp.set_index('GEOID').road_length_km).abs().max()))
print('note words',len(re.findall(r"\b[\w'-]+\b",(W/'decision_note.md').read_text())))
print('required files',[(x,(W/x).exists(),(W/x).stat().st_size if (W/x).exists() else None) for x in ['county_roads.csv','county_roads.gpkg','decision_note.md','analysis.py']])
print('task strings')
st=json.loads((W/'skill_task_state.json').read_text()); print(st['definitions'],st['validation_gates'])