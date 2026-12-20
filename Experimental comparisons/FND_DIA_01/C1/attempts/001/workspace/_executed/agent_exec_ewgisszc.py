import pandas as pd, os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'income_ranking.csv'); t=pd.read_csv(p,dtype={'GEOID':'string'}); v=t[t.income_estimate_usd.notna()]
print(t.head().to_string(index=False));print(v.iloc[0].to_dict());print('monotonic',v.income_estimate_usd.is_monotonic_decreasing,'missing rank?',t.loc[t.income_estimate_usd.isna(),'rank'].isna().all())
