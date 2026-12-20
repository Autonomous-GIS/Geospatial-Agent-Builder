import pandas as pd, os
from pathlib import Path
x=pd.read_csv(Path(os.environ['AGENT_WORKSPACE'])/'results.csv')
base=x[x.scenario=='open_all_types_unknown_excluded'].set_index('GEOID').sort_index()
for sid,g in x.groupby('scenario'):
 if sid==base.scenario.iloc[0]:continue
 q=g.set_index('GEOID').sort_index()
 corr=base.rate_per_1000.corr(q.rate_per_1000,method='spearman')
 diff=q.rank_high_to_low-base.rank_high_to_low
 print(sid,'spearman',round(corr,3),'ranks changed',int((diff!=0).sum()),'max abs shift',int(diff.abs().max()),'rate changes',int((abs(base.rate_per_1000-q.rate_per_1000)>1e-10).sum()))
 print('max movements',diff.sort_values().head(4).to_dict(),diff.sort_values().tail(4).to_dict())
 print('Top five',q.nlargest(5,'rate_per_1000')[['county','rate_per_1000','rank_high_to_low']].values.tolist())
print('\nopen known missing')
print(base[base.unknown_bed_facilities>0][['county','eligible_facilities','unknown_bed_facilities','recorded_beds','rate_per_1000']].to_string())
print('\nzero / rate bottom')
print(base[base.rate_per_1000==0][['county','eligible_facilities','rate_per_1000','rank_high_to_low']].to_string())
