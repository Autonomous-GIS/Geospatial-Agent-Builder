import os,json,geopandas as gpd,pandas as pd
w=os.environ['AGENT_WORKSPACE']; d=os.environ['AGENT_DATA_DIR']; p=os.path.join(d,'nta_population_brooklyn.gpkg')
print('workspace files',[(f,os.path.exists(os.path.join(w,f)),os.path.getsize(os.path.join(w,f)) if os.path.exists(os.path.join(w,f)) else None) for f in ['brooklyn_age65_share_briefing.png','brooklyn_age65_share_briefing.pdf','brooklyn_age65_share_by_nta.csv','skill_task_state.json'])
s=json.load(open(os.path.join(w,'skill_task_state.json'))); print('state',s['verified_evidence'],s['unresolved_assumptions'],s['validation_gates'])
g=gpd.read_file(p)
print('input metadata',json.load(open(p+'.metadata.json')))
print('top',g.nlargest(3,'age65_share_pct')[['ntaname','age65_share_pct']].values.tolist())
print('bottom',g.nsmallest(3,'age65_share_pct')[['ntaname','age65_share_pct','total_population_estimate']].values.tolist())
print('nulls',int(g.age65_share_pct.isna().sum()),'rows',len(g))