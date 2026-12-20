import pandas as pd, os, json
p=os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv')
df=pd.read_csv(p,dtype=str,keep_default_na=False)
print(df.shape,df.columns.tolist())
for c in ['state','county','county_fips','status','type']:
 print('\n',c,df[c].value_counts().head(20).to_dict())
sub=df[(df.state.str.upper()=='FL') & ((df.county.str.lower()=='broward') | (df.county_fips=='12011'))]
print('FL Broward identified',len(sub),'open',sum(sub.status.str.upper()=='OPEN'))
print(sub.to_string(index=False))