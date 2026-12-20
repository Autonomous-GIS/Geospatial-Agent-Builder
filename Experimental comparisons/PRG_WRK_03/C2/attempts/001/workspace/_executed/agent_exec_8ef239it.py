import os,pathlib,pandas as pd,numpy as np,hashlib,subprocess
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); d=pathlib.Path(os.environ['AGENT_DATA_DIR'])
h=pd.read_csv(d/'hospitals.csv'); p=pd.read_csv(d/'county_population.csv'); o=pd.read_csv(w/'results.csv',dtype={'county_fips':'string'})
az=h.loc[h.state.eq('AZ')].copy(); op=az.loc[az.status.eq('OPEN')]
paz=p.loc[p.state_fips.eq(4)].copy()
# Independent raw aggregate and assertions.
assert len(h)==1703 and len(az)==144 and (az.status=='OPEN').sum()==135 and (az.status=='CLOSED').sum()==9
assert op.beds.notna().sum()==101 and op.beds.isna().sum()==34 and op.beds.sum()==15307
assert paz.population_2024.sum()==7582384
assert np.isclose(15307/7582384*1000,2.018758,atol=0.0000005)
assert len(o)==16 and (o.geography_type=='COUNTY').sum()==15 and (o.geography_type=='STATEWIDE').sum()==1
state=o[o.geography_type.eq('STATEWIDE')].iloc[0]
for col, val in {'hospital_records':144,'recorded_open_hospital_count':135,'recorded_closed_hospital_count':9,'other_or_missing_status_count':0,'open_hospitals_with_known_beds':101,'open_hospitals_with_unknown_beds':34,'known_open_beds':15307,'population_2024':7582384}.items(): assert state[col]==val,(col,state[col],val)
# independently reproduce each county metrics by FIPS and compare
for _,r in o[o.geography_type.eq('COUNTY')].iterrows():
 fid=int(r.county_fips)
 rec=az[az.county_fips==fid]; oo=rec[rec.status.eq('OPEN')]; pp=int(paz.loc[paz.GEOID.eq(fid),'population_2024'].iloc[0])
 assert r.hospital_records==len(rec)
 assert r.recorded_open_hospital_count==len(oo)
 assert r.recorded_closed_hospital_count==(rec.status=='CLOSED').sum()
 assert r.open_hospitals_with_known_beds==oo.beds.notna().sum()
 assert r.open_hospitals_with_unknown_beds==oo.beds.isna().sum()
 assert r.known_open_beds==oo.beds.sum()
 assert np.isclose(r.known_open_beds_per_1000_residents,oo.beds.sum()/pp*1000,atol=5e-7)
note=(w/'decision_note.md').read_text(); print('word_count',len(note.split()),'all county checks passed','state row',state.to_dict())
print('output schema',list(o.columns)); print('file sizes', {n:(w/n).stat().st_size for n in ['results.csv','decision_note.md','analysis.py']})
# check rerun, and artifact unchanged deterministic
before=hashlib.sha256((w/'results.csv').read_bytes()).hexdigest(); r=subprocess.run(['python',str(w/'analysis.py'),'--data-dir',str(d),'--output',str(w/'recheck.csv')],capture_output=True,text=True); assert r.returncode==0,r.stderr
assert hashlib.sha256((w/'recheck.csv').read_bytes()).hexdigest()==before
(w/'recheck.csv').unlink(); print('rerun passed:',r.stdout.strip())