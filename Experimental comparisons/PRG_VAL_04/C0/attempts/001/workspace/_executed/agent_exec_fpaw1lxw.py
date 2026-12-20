import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'acs_pa.csv')
df=pd.read_csv(p)
print(df.shape, df.dtypes.to_dict())
cc=df[(df.state==42)&(df.county==27)]
print('cc rows',len(cc),'unique geoid',cc.GEOID.nunique())
print(cc[['NAME','GEOID','poverty_universe_est','below_poverty_est']].to_string(index=False))
print('\nnulls',df.isna().sum().to_dict())
print('negative?',(df[['poverty_universe_est','below_poverty_est']]<0).sum().to_dict())
print('below > universe', (df.below_poverty_est>df.poverty_universe_est).sum())
print('duplicates GEOID',df.GEOID.duplicated().sum())