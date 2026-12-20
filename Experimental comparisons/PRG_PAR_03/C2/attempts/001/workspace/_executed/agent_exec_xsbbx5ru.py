import os, sys, subprocess, json
from pathlib import Path
import pandas as pd, geopandas as gpd
from shapely.geometry import Point
w=Path(os.environ['AGENT_WORKSPACE']); inp=Path(os.environ['AGENT_DATA_DIR'])
paths=[w/'analysis.py',w/'results.csv',w/'decision_note.md',w/'skill_task_state.json']
print('ARTIFACTS',[(p.name,p.exists(),p.stat().st_size if p.exists() else None) for p in paths])
# Independently recompute expected recorded selection and geometry metrics
raw=pd.read_csv(inp/'hospitals.csv'); out=pd.read_csv(w/'results.csv')
expected=raw[(raw.state.str.strip().str.upper()=='TX')&(raw.county.str.strip().str.upper()=='TRAVIS')&(raw.status.str.strip().str.upper()=='OPEN')].copy()
print('expected output rows',len(expected),len(out),'selected ids unique',expected.hospital_id.is_unique,out.hospital_id.is_unique)
print('exact id set',set(expected.hospital_id)==set(out.hospital_id),'attributes status/county',out.status.value_counts().to_dict(),out.county.value_counts().to_dict())
c=gpd.read_file(inp/'counties.geojson'); c=c[c.GEOID.astype(str).str.zfill(5)=='48453']; print('target polygon count',len(c),'crs',c.crs,'geom',c.geometry.iloc[0].geom_type,'valid',c.geometry.is_valid.tolist())
p=gpd.GeoDataFrame(expected,geometry=gpd.points_from_xy(expected.longitude,expected.latitude),crs='EPSG:4326').to_crs('EPSG:32614')
cg=c.to_crs('EPSG:32614').geometry.iloc[0]
calc=pd.DataFrame({'hospital_id':expected.hospital_id.values,'inside':[cg.covers(g) for g in p.geometry],'distance':[g.distance(cg.boundary) for g in p.geometry]})
z=out.merge(calc,on='hospital_id',suffixes=('_out','_calc'),validate='one_to_one')
print('inside equal', (z.inside_travis_geometry==z.inside).all(),'dist max abs diff', (z.boundary_distance_m-z.distance).abs().max(), 'flags0 consistent', (z.boundary_review_0m==(z.distance<=0)).all(),'flags10 consistent',(z.boundary_review_10m==(z.distance<=10)).all())
print('CSV flag totals',out.boundary_review_0m.sum(),out.boundary_review_10m.sum(),'min distance',out.boundary_distance_m.min())
print('metadata dates exist?', [k for k in raw.columns if 'date' in k.lower()], 'source sample distinct',raw.source.nunique())
print('note words',len((w/'decision_note.md').read_text().split()))
# rerun from command line to assert reproducibility
r=subprocess.run([sys.executable,str(w/'analysis.py'),'--input-dir',str(inp),'--output',str(w/'audit_results.csv')],capture_output=True,text=True)
print('rerun',r.returncode,r.stdout.strip(),r.stderr.strip())
if (w/'audit_results.csv').exists(): print('rerun byte-equivalent csv', (w/'results.csv').read_bytes()==(w/'audit_results.csv').read_bytes())