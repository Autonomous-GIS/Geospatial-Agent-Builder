import os,pandas as pd
D=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv'))
x=D[(D.state=='TX')&(D.county_fips==48201)].copy()
g=x.groupby(['latitude','longitude'],dropna=False).agg(n=('hospital_id','size'),opens=('status',lambda s:(s=='OPEN').sum()),names=('name',lambda s:' | '.join(s)),ids=('hospital_id',lambda s:','.join(map(str,s))),status=('status',lambda s:', '.join(s))).reset_index()
print('rows',len(x),'unique coords',len(g),'groups >1',sum(g.n>1),'open rows',sum(x.status=='OPEN'),'open unique coords',len(g[g.opens>0]))
print(g[g.n>1].to_string(index=False)); print('\nstatus counts',x.status.value_counts(dropna=False).to_dict()); print('open multiple groups',g[g.opens>1].to_string(index=False))
print('null coords',x[['latitude','longitude']].isna().any(axis=1).sum(), 'IDs duplicates',x.hospital_id.duplicated().sum())
