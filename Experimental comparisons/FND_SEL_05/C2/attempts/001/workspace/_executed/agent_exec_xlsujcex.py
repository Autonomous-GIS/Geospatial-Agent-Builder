import os, pathlib, pandas as pd, geopandas as gpd, numpy as np, json, subprocess
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); data=pathlib.Path(os.environ['AGENT_DATA_DIR'])
for f in ['results.csv','decision_note.md','analysis.py','skill_task_state.json']:
 p=ws/f; print(f,p.exists(),p.stat().st_size if p.exists() else None)
# Repeat script to ensure successful reproducibility
r=subprocess.run(['python',str(ws/'analysis.py')],capture_output=True,text=True)
print('rerun',r.returncode,r.stdout.strip().splitlines()[:5],r.stderr[:300])
res=pd.read_csv(ws/'results.csv',dtype={'GEOID':str}); note=(ws/'decision_note.md').read_text();
print('result shape/ids',res.shape,res.GEOID.nunique(),res.GEOID.isna().sum(),'popmissing',res.population_estimate.isna().sum())
print('note words',len(note.split()),'files')
# independent verify a King tract's 10km metrics using projected geometries and raw data
tr=gpd.read_file(data/'tracts_wa.gpkg'); tr['GEOID']=tr.GEOID.astype(str).str.zfill(11); t=tr[(tr.STATEFP.astype(str).str.zfill(2)=='53')&(tr.COUNTYFP.astype(str).str.zfill(3)=='033')].copy().to_crs(32610)
h=pd.read_csv(data/'hospitals.csv'); h=h[h.status.eq('OPEN')].dropna(subset=['latitude','longitude'])
hp=gpd.GeoDataFrame(h,geometry=gpd.points_from_xy(h.longitude,h.latitude),crs=4326).to_crs(32610)
gid='53033032604'; row=t[t.GEOID==gid].iloc[0]; pt=row.geometry.representative_point(); dist=hp.geometry.distance(pt); m=dist<=10000
known=hp.loc[m,'beds'].dropna().sum(); pop=pd.read_csv(data/'acs_wa.csv',dtype={'GEOID':str}); p=float(pop.loc[pop.GEOID.str.zfill(11)==gid,'total_population_est'].iloc[0]); out=res[res.GEOID==gid].iloc[0]
print('independent test',gid,'nearby',int(m.sum()),'beds',known,'pop',p,'rate',known*1000/p,'reported',out.open_facilities_10km,out.known_beds_10km,out.known_beds_per_1000_pop_10km)
print('nearest state counts',res.nearest_open_hospital_id.map(h.set_index('hospital_id').state).value_counts().to_dict())
print('out-of-King WA facility contributes tract count check:')
# count tracts with a WA open site outside King county within 10km
outside=hp[(hp.state=='WA')&(hp.county!='King')]
counts=[]
for geom in t.geometry:
 counts.append(int((outside.geometry.distance(geom.representative_point())<=10000).sum()))
print(sum(c>0 for c in counts),max(counts))