import pandas as pd,numpy as np,os
p=pd.read_csv(os.path.join(os.environ['AGENT_WORKSPACE'],'pa_pm25_analysis.csv'));g=p[p.scenario.eq('primary_24h_first')];idx=['state_fips','county_fips','site_num'];w=g.pivot(index=idx,columns='year',values='annual_mean_ug_m3');n=g.pivot(index=idx,columns='year',values='valid_site_days');d=w[2024]-w[2023];
for name,weights in [('min_days',n.min(axis=1)),('mean_days',n.mean(axis=1)),('pooled_year_specific',None)]:
 if weights is not None: print(name,np.average(d,weights=weights),np.average(w[2023],weights=weights),np.average(w[2024],weights=weights))
