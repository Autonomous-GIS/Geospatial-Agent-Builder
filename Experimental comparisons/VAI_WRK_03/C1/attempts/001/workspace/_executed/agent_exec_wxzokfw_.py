import pandas as pd, os, json
D=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(os.path.join(D,'hospitals.csv'))
pa=h[h.state.eq('PA')]
print('PA',pa.shape)
print(pa.to_string(index=False))
pop=pd.read_csv(os.path.join(D,'county_population.csv')); print(pop[(pop.state_name=='Pennsylvania')&(pop.county_name.str.contains('Centre'))].to_string(index=False))
