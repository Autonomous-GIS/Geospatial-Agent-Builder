import os, pathlib, subprocess, sys, pandas as pd, geopandas as gpd, json, itertools
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); data=pathlib.Path(os.environ['AGENT_DATA_DIR'])
# Re-run deliverable script to ensure it reproduces submitted results.
r=subprocess.run([sys.executable,str(ws/'analysis.py')],capture_output=True,text=True)
print('rerun exit=',r.returncode); print(r.stdout); print(r.stderr)
assert r.returncode==0
# Independent result-file integrity and eligibility verification.
out=pd.read_csv(ws/'results.csv',dtype={'tract_geoid':str})
assert out.shape==(40,10)
assert out.groupby('adjacency').tract_geoid.nunique().to_dict()=={'corner_inclusive':20,'shared_edge':20}
assert not out.duplicated(['adjacency','tract_geoid']).any()
assert out.groupby(['adjacency','group_id']).size().eq(out.groupby(['adjacency','group_id']).group_size.first()).all()
# independently recompute rates / median and confirm listed members/rates
acs=pd.read_csv(data/'acs_pa.csv',dtype={'GEOID':str,'state':str,'county':str})
ct=acs[(acs.state=='42')&(acs.county=='027')].copy()
ct['rate']=pd.to_numeric(ct.below_poverty_est,errors='coerce')/pd.to_numeric(ct.poverty_universe_est,errors='coerce').replace(0,float('nan'))
med=ct.rate.median(); selected=set(ct.loc[ct.rate>=med,'GEOID'])
assert abs(med-out.tract_rate_median_cutoff.iloc[0])<1e-10
assert selected==set(out.loc[out.adjacency=='shared_edge','tract_geoid'])
assert out.groupby('adjacency').apply(lambda z: {frozenset(x.tract_geoid) for _,x in z.groupby('group_id')},include_groups=False).iloc[0] == out.groupby('adjacency').apply(lambda z: {frozenset(x.tract_geoid) for _,x in z.groupby('group_id')},include_groups=False).iloc[1]
print('verified output; median',med,'eligible',len(selected),'rows',len(out),'note words',len((ws/'decision_note.md').read_text().split()))
print('artifacts',[(n,(ws/n).exists(),(ws/n).stat().st_size) for n in ['results.csv','decision_note.md','analysis.py']])