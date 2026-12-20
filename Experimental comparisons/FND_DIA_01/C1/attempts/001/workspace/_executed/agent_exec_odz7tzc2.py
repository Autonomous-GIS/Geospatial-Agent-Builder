import pandas as pd, os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'income_ranking.csv')
d=pd.read_csv(p,dtype={'GEOID':str})
print(d.dtypes, d.isna().sum().to_dict(), d.head().to_dict('records'))