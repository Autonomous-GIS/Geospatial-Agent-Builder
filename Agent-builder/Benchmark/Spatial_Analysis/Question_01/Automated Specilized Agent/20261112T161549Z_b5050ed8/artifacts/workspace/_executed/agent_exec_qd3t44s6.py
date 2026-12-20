import os,geopandas as gpd,pandas as pd,numpy as np,json
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
nta=gpd.read_file(os.path.join(D,'nta_population_brooklyn.gpkg'))
print('non-null pop',nta.total_population_estimate.notna().sum(),'less100',nta.total_population_estimate.notna().sum() and (nta.total_population_estimate<100).sum(),'null rows')
print(nta[nta.total_population_estimate.isna()| (nta.total_population_estimate<100)][['nta2020','ntaname','total_population_estimate','age65_count_estimate']].to_string(index=False))
# Update state corrections
p=os.path.join(W,'skill_task_state.json'); s=json.load(open(p))
s['verified_evidence']['Brooklyn NTA join']['population_nonnull']=int(nta.total_population_estimate.notna().sum())
s['verified_evidence']['Brooklyn NTA join']['population_valid_ge_100']=int((nta.total_population_estimate>=100).sum())
s['verified_evidence']['Brooklyn NTA join']['population_null']=int(nta.total_population_estimate.isna().sum())
s['verified_evidence']['Brooklyn NTA join']['population_below_100_nonnull']=int((nta.total_population_estimate.notna() & (nta.total_population_estimate<100)).sum())
# fix phrase based on values
s['completed_operations']=[x.replace('55 have resident population >=100; 14 null-population NTAs excluded','54 have resident population >=100; 14 null-population and 1 <100-population NTA excluded') for x in s['completed_operations']]
json.dump(s,open(p,'w'),indent=2)
