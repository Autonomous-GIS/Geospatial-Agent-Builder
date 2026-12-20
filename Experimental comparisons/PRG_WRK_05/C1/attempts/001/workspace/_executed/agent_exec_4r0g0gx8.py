import os,sys
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
sys.path.insert(0,str(w))
import analysis
r,s=analysis.run(Path(os.environ['AGENT_DATA_DIR']),w)
print(s)
print('rows',len(r),'flag counts',r[['high_poverty','limited_proximity','priority_both']].sum().to_dict())
print('priority sample',r[r.priority_both][['GEOID','NAME','total_population_est','poverty_rate','nearest_hospital_distance_km','nearest_hospital_county']].to_string(index=False))
print('rate median',r.poverty_rate.median(),'dist median',r.nearest_hospital_distance_km.median(),'max dist',r.nearest_hospital_distance_km.max())
print('facility coverage outside Travis nearest count',sum(r.nearest_hospital_county_fips!='48453'))
