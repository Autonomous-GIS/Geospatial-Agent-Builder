import pandas as pd, os
p=os.environ['AGENT_WORKSPACE']+'/maricopa_indicator_comparison.csv'; d=pd.read_csv(p)
metrics=['nearest_open_hospital_km','nearest_open_general_acute_hospital_km','open_hospitals_within_10km','open_hospitals_within_25km','open_general_acute_within_10km','open_general_acute_within_25km']
print(d[metrics].corr(method='spearman').round(3).to_string())
# top 10% low-access groups
n=round(len(d)*.1)
sets={m:set(d.nlargest(n,m).GEOID) if 'nearest' in m else set(d.nsmallest(n,m).GEOID) for m in metrics}
for m,s in sets.items(): print(m,'n',len(s),'cutoff',d[m].nlargest(n).min() if 'nearest' in m else d[m].nsmallest(n).max())
for a,b in [('nearest_open_hospital_km','nearest_open_general_acute_hospital_km'),('nearest_open_hospital_km','open_hospitals_within_10km'),('nearest_open_hospital_km','open_hospitals_within_25km')]: print(a,b,'overlap',len(sets[a]&sets[b]),'/',n)
print('county pop',pd.read_csv(os.environ['AGENT_DATA_DIR']+'/county_population.csv').query('GEOID==4013').population_2024.iloc[0])