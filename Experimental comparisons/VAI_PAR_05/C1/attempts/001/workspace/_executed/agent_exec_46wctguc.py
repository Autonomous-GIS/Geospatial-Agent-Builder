import pandas as pd, os
from pathlib import Path
x=pd.read_csv(Path(os.environ['AGENT_WORKSPACE'])/'results.csv')
for sid,g in x.groupby('scenario'):
 print('\n',sid,'state beds',g.recorded_beds.sum(),'state rate',g.recorded_beds.sum()/g.population_2024.sum()*1000)
 print('range',g.rate_per_1000.min(),g.rate_per_1000.max(),'top',g.nlargest(5,'rate_per_1000')[['county','rate_per_1000','rank_high_to_low']].to_dict('records'))
base=x[x.scenario=='open_all_types_unknown_excluded'].set_index('GEOID')
for sid,g in x.groupby('scenario'):
 if sid==base.scenario.iloc[0]:continue
 q=g.set_index('GEOID')
 print(sid,'spearman',base.rate_per_1000.corr(q.rate_per_1000,method='spearman'),'rank changes',int((base.rank_high_to_low!=q.rank_high_to_low).sum()),'max abs rank delta',int((base.rank_high_to_low-q.rank_high_to_low).abs().max()),'rates changed',(abs(base.rate_per_1000-q.rate_per_1000)>1e-10).sum())
 print('largest rank moves', (q.rank_high_to_low-base.rank_high_to_low).sort_values().head(3).to_dict(),(q.rank_high_to_low-base.rank_high_to_low).sort_values().tail(3).to_dict())
# county order baseline and closed changes
print('\nopen bottom 10')
print(base.reset_index().nsmallest(10,'rate_per_1000')[['county','rate_per_1000','rank_high_to_low']].to_string(index=False))
print('missing counties')
print(x[x.scenario=='open_all_types_unknown_excluded'].query('unknown_bed_facilities>0')[['county','eligible_facilities','unknown_bed_facilities','recorded_beds','rate_per_1000']].to_string(index=False))
# proper aggregate open acute rate
