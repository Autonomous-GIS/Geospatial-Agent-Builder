import os,pathlib,pandas as pd, json
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); r=pd.read_csv(w/'results.csv')
print(r.groupby('group_id',dropna=False).agg(n=('GEOID','size'),pop=('total_population_est','sum'),selected=('at_or_above_p75','sum')).to_string())
print('priority members',r[r.recommended_for_field_review][['GEOID','poverty_rate','poverty_universe_est','total_population_est']].to_string(index=False))
print('invalid',r[~r.poverty_rate.notna()][['GEOID','poverty_universe_est','at_or_above_p75','group_id']].to_dict('records'))
