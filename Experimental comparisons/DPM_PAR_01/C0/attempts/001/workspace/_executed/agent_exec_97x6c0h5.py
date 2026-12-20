import pandas as pd,numpy as np,os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'pa_pm25_analysis.csv'); d=pd.read_csv(p,dtype={'state_fips':str,'county_fips':str,'site_num':str})
for sc,g in d.groupby('scenario'):
 print(sc, 'rows',len(g),'by year',g.groupby('year').size().to_dict(),'duration cols',g[['selected_1hour_records','selected_24hour_records','selected_24hr_block_records']].sum().to_dict())
g=d[d.scenario.eq('primary_24h_first')];w=g.pivot(index=['state_fips','county_fips','site_num'],columns='year',values='annual_mean_ug_m3');days=g.pivot(index=['state_fips','county_fips','site_num'],columns='year',values='valid_site_days');delta=w[2024]-w[2023]
print('weighted',np.average(w[2023],weights=days[2023]),np.average(w[2024],weights=days[2024]),'delta',np.average(w[2024],weights=days[2024])-np.average(w[2023],weights=days[2023]))
print('day median',days.median().to_dict(),'day range',days.min().to_dict(),days.max().to_dict(),'strict cut',int(((days[2023]>=274)&(days[2024]>=275)).sum()))
print('decrease',int((delta<0).sum()),'no increase',int((delta>=0).sum()),'minmax',delta.min(),delta.max())
print('same primary and 24h?')
