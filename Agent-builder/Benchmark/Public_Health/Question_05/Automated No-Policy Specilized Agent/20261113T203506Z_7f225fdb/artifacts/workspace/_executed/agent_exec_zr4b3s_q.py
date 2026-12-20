import pandas as pd, os, numpy as np
D=os.environ['AGENT_DATA_DIR']; p=pd.read_csv(os.path.join(D,'places_nyc_tracts.csv'),dtype={'tractfips':str}); s=pd.read_csv(os.path.join(D,'svi_nyc_tracts.csv'),dtype={'FIPS':str})
m=p.merge(s,left_on='tractfips',right_on='FIPS',how='left',validate='one_to_one')
cols=s.columns[3:]
print('matching missing by indicator')
for c in cols:
 valid=m[c].notna()&(m[c]!=-999)
 print(c,'valid',valid.sum(),'missing',(~valid).sum(),'missing asthma mean',round(m.loc[~valid,'casthma_crudeprev'].mean(),2) if (~valid).any() else None,'valid asthma mean',round(m.loc[valid,'casthma_crudeprev'].mean(),2))
print('asthma stats',p.casthma_crudeprev.describe().round(2).to_dict())
print('CI sample',p.casthma_crude95ci.head().tolist())
print('pop stats',p.totalpop18plus.describe().round(0).to_dict())
for c in cols:
 v=m[c].where(m[c]!=-999)
 x=pd.DataFrame({'asthma':m.casthma_crudeprev,'svi':v}).dropna()
 print(c,'n',len(x),'pearson',x.corr(method='pearson').iloc[0,1].round(3),'spearman',x.corr(method='spearman').iloc[0,1].round(3),'svi mean',v.mean().round(3),'minmax',v.min(),v.max())
 # weighted Pearson via adults
 w=m.loc[x.index,'totalpop18plus'].to_numpy(dtype=float); a=x.asthma.to_numpy(); b=x.svi.to_numpy();
 ma=np.average(a,weights=w); mb=np.average(b,weights=w); cov=np.average((a-ma)*(b-mb),weights=w); print(' weighted r',round(cov/np.sqrt(np.average((a-ma)**2,weights=w)*np.average((b-mb)**2,weights=w)),3))
