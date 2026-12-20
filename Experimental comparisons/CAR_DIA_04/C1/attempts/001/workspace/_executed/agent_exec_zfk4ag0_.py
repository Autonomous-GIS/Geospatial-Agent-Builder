import pandas as pd, geopandas as gpd, os, numpy as np
r=os.environ['AGENT_DATA_DIR']; d=pd.read_csv(r+'/acs_az.csv',dtype={'GEOID':str}); g=gpd.read_file(r+'/tracts_az.gpkg', dtype={'GEOID':str})
print(d.shape,d.GEOID.dtype,d.GEOID.duplicated().sum(),d.GEOID.str.len().value_counts().to_dict())
p=d[(d.state==4)&(d.county==19)]
print('pima csv',p.shape,'dups',p.GEOID.duplicated().sum(),'missing nums',p[['poverty_universe_est','below_poverty_est']].isna().sum().to_dict())
j=g[g.STATEFP.eq('04')&g.COUNTYFP.eq('019')]
print('tracts',j.shape,'dups',j.GEOID.duplicated().sum(),'key mismatch',len(set(j.GEOID)-set(p.GEOID)),len(set(p.GEOID)-set(j.GEOID)))
x=p.merge(j[['GEOID','NAME']],on='GEOID',how='outer',indicator=True)
print(x['_merge'].value_counts())
x['rate']=x.below_poverty_est/x.poverty_universe_est*100
x['rounded']=x.rate.round()
x['exactclass']=pd.cut(x.rate,[-np.inf,10,20,30,np.inf],labels=['<10','10-<20','20-<30','30+'],right=False)
x['roundclass']=pd.cut(x.rounded,[-np.inf,10,20,30,np.inf],labels=['<10','10-<20','20-<30','30+'],right=False)
print(x.rate.describe(percentiles=[.1,.25,.5,.75,.9]))
print('changes', (x.exactclass !=x.roundclass).sum());print(x[x.exactclass!=x.roundclass][['GEOID','NAME_x','poverty_universe_est','below_poverty_est','rate','rounded','exactclass','roundclass']].to_string(index=False))
print('valid',x.rate.notna().sum(),'zero denom',(x.poverty_universe_est==0).sum())