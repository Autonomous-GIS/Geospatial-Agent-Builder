import os,pandas as pd
ws=os.environ['AGENT_WORKSPACE']
for f in ['association_check.csv','decision_note.md','analysis.py']:
 p=os.path.join(ws,f); print(f,os.path.getsize(p),'bytes')
df=pd.read_csv(os.path.join(ws,'association_check.csv'))
print(df[['eligible_tracts','excluded_county_tracts','lower_group_tracts','higher_group_tracts','lower_group_population_weighted_nearest_km','higher_group_population_weighted_nearest_km','higher_minus_lower_km','higher_poverty_group_farther']].to_string(index=False))
print('note word count',len(open(os.path.join(ws,'decision_note.md')).read().split()))
