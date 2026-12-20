import os,sys
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']);sys.path.insert(0,str(ws));import analysis
out,s=analysis.run(os.environ['AGENT_DATA_DIR'],ws/'results.csv')
print(s); print('status',out.screen_status.value_counts().to_dict())
print(out.loc[out.screen_status=='INCLUDED',['GEOID','NAME','total_population_est','poverty_rate','nearest_open_hospital_km','nearest_open_hospital_name','nearest_open_hospital_county']].to_string(index=False))
print('distance range',out.nearest_open_hospital_km.min(),out.nearest_open_hospital_km.max())
print('invalid',out[out.poverty_rate.isna()][['GEOID','poverty_universe_est','below_poverty_est']].to_dict('records'))
