import os,pathlib,pandas as pd,json, numpy as np
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
r=pd.read_csv(W/'county_bed_rates.csv',dtype={'county_fips':str}); m=(W/'methods.md').read_text()
print('csv shape',r.shape,'columns',list(r.columns),'county ids',len(set(r.county_fips)),r.county_fips.tolist())
print('rank order valid',r.rank_beds_per_1000_desc.tolist()==list(range(1,16)))
print('rate max diff',np.max(np.abs(r.rate_beds_per_1000_residents-r.recorded_beds/r.population_2024*1000)))
print('sums beds/pop',r.recorded_beds.sum(),r.population_2024.sum())
h=pd.read_csv(D/'hospitals.csv'); p=pd.read_csv(D/'county_population.csv')
print('source AZ rows/open/missing/known beds',len(h[h.state.eq('AZ')]),len(h[(h.state.eq('AZ'))&(h.status.eq('OPEN'))]),h[(h.state.eq('AZ'))&(h.status.eq('OPEN'))].beds.isna().sum(),h[(h.state.eq('AZ'))&(h.status.eq('OPEN'))].beds.sum())
print('pop Arizona rows/sum',len(p[(p.state_fips==4)&(p.state_name=='Arizona')]),p[(p.state_fips==4)&(p.state_name=='Arizona')].population_2024.sum())
print('methods chars',len(m),'file exists', (W/'methods.md').exists())
print('highest lowest',r.iloc[0][['county','rate_beds_per_1000_residents']].to_dict(),r.iloc[-1][['county','rate_beds_per_1000_residents']].to_dict())
# read data artifacts ensure no accidental float ids
print('csv rows last',r.tail(3).to_string(index=False))