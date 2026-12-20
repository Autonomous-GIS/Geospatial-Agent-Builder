import os,sys,subprocess,json,pandas as pd
w=os.environ['AGENT_WORKSPACE']; r=subprocess.run([sys.executable,os.path.join(w,'analysis.py')],capture_output=True,text=True,timeout=300)
print('rerun exit',r.returncode,'stderr',r.stderr[-400:]); print(r.stdout.splitlines()[:4])
d=pd.read_csv(os.path.join(w,'map_data.csv'))
print('csv',len(d),d.GEOID.nunique(),'missing',int(d.isna().sum().sum()),'class counts',d.choropleth_class.value_counts().sort_index().to_dict())
print('top/bottom',d.iloc[0].NAME,d.iloc[0].road_miles_per_100_land_sqmi,d.iloc[-1].NAME,d.iloc[-1].road_miles_per_100_land_sqmi)
print('sizes',[(f,os.path.getsize(os.path.join(w,f))) for f in ['map.png','map_data.csv','decision_note.md','analysis.py']])
state=json.load(open(os.path.join(w,'skill_task_state.json'))); state['verified_evidence'].append('Independent sanity check: EPSG:5070 projected-length sum differs from geodesic total by 0.0017%; all 480,810 road features are AZ-tagged and have a county assignment; supplied land area compared with projected county polygon area (small expected definition/geometry differences).')
state['completed_operations'].append('Audited MTFCC filter wording against supplied code/feature labels; documented the filter as operational and the road inventory as a proxy.')
state['next_action']='Deliver all requested artifacts and state limitations.'
json.dump(state,open(os.path.join(w,'skill_task_state.json'),'w'),indent=2)
print('note words',len(open(os.path.join(w,'decision_note.md')).read().split()))