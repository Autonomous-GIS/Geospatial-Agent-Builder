import os,pandas as pd
p=pd.read_csv(os.path.join(os.environ['AGENT_WORKSPACE'],'results.csv'))
t=p[p.record_type=='tract']; e=t[t.eligible==True]; x=t[t.eligible==False]
print('coverage count',len(e),len(t),len(e)/len(t)*100)
print('pop',e.total_population_est.sum(),t.total_population_est.sum(),e.total_population_est.sum()/t.total_population_est.sum()*100)
print('area',e.ALAND.sum(),t.ALAND.sum(),e.ALAND.sum()/t.ALAND.sum()*100)
print(x[['GEOID','tract_name','total_population_est','ALAND']].to_string(index=False))
print('income range',e.median_household_income_usd_est.min(),e.median_household_income_usd_est.max())