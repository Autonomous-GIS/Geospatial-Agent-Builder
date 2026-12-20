import geopandas as gpd, os, json, pandas as pd, numpy as np
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
a=gpd.read_file(os.path.join(D,'school_summary_a.gpkg')); b=gpd.read_file(os.path.join(D,'school_summary_b.gpkg')); n=gpd.read_file(os.path.join(D,'nta_brooklyn.gpkg')); s=gpd.read_file(os.path.join(D,'schools_brooklyn.gpkg'))
state={'objective':'Assess disagreement between two school-by-neighborhood summaries using supplied school point records and Brooklyn NTA boundaries.','definitions':{'unit':'neighborhood identified by nta2020','outcome':'school_count','observations':'600 supplied point school records','geometry':'point-in-polygon assignment to NTA polygons','CRS':'all supplied layers EPSG:4326'},'method':'Compare summary values by NTA key; independently reconstruct point counts using spatial predicates; inspect records, boundary cases, duplicate identifiers, coverage and geometry consistency.','inputs':{},'evidence_paths':[os.path.join(D,x) for x in os.listdir(D)],'operations_completed':[],'assumptions_unresolved':[],'validation_gates':[],'next_action':'Compute row-level deltas and reconstruct counts/edge cases.'}
for nm,g in [('summary_a',a),('summary_b',b),('boundaries',n),('schools',s)]:
 state['inputs'][nm]={'path':os.path.join(D,nm+'.gpkg'),'features':len(g),'CRS':str(g.crs),'columns':list(g.columns)}
with open(os.path.join(W,'skill_task_state.json'),'w') as f: json.dump(state,f,indent=2)
print('summary total',a.school_count.sum(),b.school_count.sum(),'schools',len(s))
comp=a[['nta2020','school_count']].merge(b[['nta2020','school_count']],on='nta2020',suffixes=('_a','_b')).merge(n[['nta2020','ntaname']],on='nta2020')
comp['delta_b_minus_a']=comp.school_count_b-comp.school_count_a
print('diff rows',int((comp.delta_b_minus_a!=0).sum()),'delta sum',comp.delta_b_minus_a.sum(),'abs sum',comp.delta_b_minus_a.abs().sum())
print(comp.loc[comp.delta_b_minus_a!=0,['nta2020','ntaname','school_count_a','school_count_b','delta_b_minus_a']].to_string(index=False))
print('A/B all keys',a.nta2020.nunique(),b.nta2020.nunique(),'same boundary geometries A vs N',a.geometry.equals(n.geometry))
print('duplicate/null ATS',s.ATS.isna().sum(),s.ATS.duplicated().sum(),'coords null',s.geometry.isna().sum(),s.geometry.is_empty.sum(),'valid boundary',n.geometry.is_valid.all())