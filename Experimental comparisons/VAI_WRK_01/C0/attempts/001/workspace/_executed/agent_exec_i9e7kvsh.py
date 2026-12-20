import os,pandas as pd,numpy as np
w=os.environ['AGENT_WORKSPACE']; f=w+'/travis_health_geography.csv'; d=pd.read_csv(f)
# append single county denominator/statistic as reference context
# values based on 12 open, in-county general acute care sites with reported beds; county 2024 population
for col,val in [('county_open_general_acute_beds_known_sum',2455),('county_population_2024',1363767),('county_general_acute_beds_per_1000_population_2024',2455/1363767*1000)]: d[col]=val
d.to_csv(f,index=False,float_format='%.5f')
# summaries
x=d.distance_to_nearest_open_acute_miles; pop=d.population_est.fillna(0)
print('unweighted percentiles',x.quantile([0,.1,.25,.5,.75,.9,.95,1]).round(3).to_dict())
print('pop >5',int(pop[x>5].sum()),'pct',round(pop[x>5].sum()/pop.sum()*100,2),'tracts',int((x>5).sum()))
print('pop >10',int(pop[x>10].sum()),'pct',round(pop[x>10].sum()/pop.sum()*100,2),'tracts',int((x>10).sum()))
print('count nearest outside county',int((d.nearest_hospital_county!='Travis').sum()),'tracts; pop',int(pop[d.nearest_hospital_county!='Travis'].sum()))
print('nearest all number facilities',d.nearest_open_acute_hospital_id.nunique(),'CSV size',os.path.getsize(f),'columns',len(d.columns))
print(d.columns.tolist())