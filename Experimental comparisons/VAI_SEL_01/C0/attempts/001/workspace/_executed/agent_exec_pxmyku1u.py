import pandas as pd, os
p=os.environ['AGENT_WORKSPACE']+'/maricopa_indicator_comparison.csv'; d=pd.read_csv(p)
d['priority_rank_acute_count_10km']=d['open_general_acute_within_10km'].rank(method='min',ascending=True).astype(int)
d['priority_rank_acute_count_25km']=d['open_general_acute_within_25km'].rank(method='min',ascending=True).astype(int)
d.to_csv(p,index=False,float_format='%.3f')
print(d.columns.tolist()); print('rows',len(d),'unique GEOID',d.GEOID.nunique(),'missing',d.isna().sum().sum())