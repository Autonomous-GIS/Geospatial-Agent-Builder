import os,pandas as pd
p=os.path.join(os.environ['AGENT_WORKSPACE'],'population_reconciliation.csv')
df=pd.read_csv(p,dtype={'county_geoid':str})
df['county_geoid']='04013'
df.to_csv(p,index=False)
print(open(p).read())