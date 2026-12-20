import os,sys
from pathlib import Path
sys.path.insert(0,os.environ['AGENT_WORKSPACE'])
import analysis
from pathlib import Path
r,s=analysis.run(Path(os.environ['AGENT_DATA_DIR']),Path(os.environ['AGENT_WORKSPACE']))
p=r[r.priority_both]; o=r[~r.priority_both]
print('overall poor count/rate',r.below_poverty_est.sum(),r.poverty_universe_est.sum(),r.below_poverty_est.sum()/r.poverty_universe_est.sum())
print('priority rate aggregate',p.below_poverty_est.sum()/p.poverty_universe_est.sum())
print('priority pop share',p.total_population_est.sum()/r.total_population_est.sum())
print('priority poor share',p.below_poverty_est.sum()/r.below_poverty_est.sum())
for label,d in [('all',r),('priority',p),('other',o)]:print(label,len(d),d.total_population_est.sum(),d.below_poverty_est.sum(),d.poverty_universe_est.sum(),d.poverty_rate.mean(),d.nearest_hospital_distance_km.mean())
print('nonpositive poverty universe rows',r.loc[r.poverty_universe_est<=0,['GEOID','NAME','total_population_est','poverty_universe_est','below_poverty_est']].to_string(index=False))
print('nearest outside county',int((r.nearest_hospital_county_fips!='48453').sum()))
