import os,pandas as pd
c=pd.read_csv(os.environ['AGENT_WORKSPACE']+'/county_reconciliation.csv')
print(c.assign(abs=c.population_difference_2024_minus_tract_acs.abs()).nlargest(5,'abs')[['county_name','tract_population_acs_est','population_2024','population_difference_2024_minus_tract_acs','population_difference_pct_of_tract_acs']].to_string(index=False))
print('county pop ranges',c.population_difference_pct_of_tract_acs.min(),c.population_difference_pct_of_tract_acs.max())