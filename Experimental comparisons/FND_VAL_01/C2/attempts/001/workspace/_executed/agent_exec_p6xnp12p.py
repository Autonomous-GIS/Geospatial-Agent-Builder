import os,pandas as pd,json
ws=os.environ['AGENT_WORKSPACE']; b=os.environ['AGENT_DATA_DIR']
out=pd.read_csv(os.path.join(ws,'population_reconciliation.csv'))
a=pd.read_csv(os.path.join(b,'acs_az.csv')); c=pd.read_csv(os.path.join(b,'county_population.csv'))
m=a[(a.state==4)&(a.county==13)]; ce=c[(c.state_fips==4)&(c.county_fips==13)]
print('csv row count',len(out),'sum input',int(m.total_population_est.sum()),'csv sum',int(out.tract_sum_population.iloc[0]),'county input',int(ce.population_2024.iloc[0]),'csv county',int(out.county_estimate_population.iloc[0]))
print('delta input',int(m.total_population_est.sum()-ce.population_2024.iloc[0]),'csv delta',int(out.difference_tract_sum_minus_county_estimate.iloc[0]),'csv pct',out.difference_percent_of_county_estimate.iloc[0])
print('output files',[(f,os.path.getsize(os.path.join(ws,f))) for f in ['population_reconciliation.csv','comparison_note.md','skill_task_state.json']])
print(open(os.path.join(ws,'comparison_note.md')).read()[:800])
