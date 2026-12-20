import pandas as pd, numpy as np, os
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
p=pd.read_csv(os.path.join(D,'places_nyc_tracts.csv'),dtype={'tractfips':str}); s=pd.read_csv(os.path.join(D,'svi_nyc_tracts.csv'),dtype={'FIPS':str})
m=p.merge(s,left_on='tractfips',right_on='FIPS',how='inner',validate='one_to_one')
print('outcome dtype',p.casthma_crudeprev.dtype,'units observed range',p.casthma_crudeprev.min(),p.casthma_crudeprev.max(),'missing',p.casthma_crudeprev.isna().sum())
print('CIs example + count missing',p.casthma_crude95ci.iloc[:4].tolist(),p.casthma_crude95ci.isna().sum())
print('pop18plus min',p.totalpop18plus.min(),'missing',p.totalpop18plus.isna().sum())
for c in s.columns[3:]:
 valid=s[c].notna()&(s[c]!=-999)
 print(c,'range',s.loc[valid,c].min(),s.loc[valid,c].max(),'raw null',s[c].isna().sum(),'sentinel',int((s[c]==-999).sum()),'joined valid',int((m[c].notna()&(m[c]!=-999)).sum()))
# Independent recalc summaries by exact pair filtering and unweighted NYC-specific quartile.
for c in s.columns[3:]:
 x=m.loc[m[c].notna()&(m[c]!=-999),['casthma_crudeprev',c]].copy()
 print(c, 'corrs',x['casthma_crudeprev'].corr(x[c]),x['casthma_crudeprev'].corr(x[c],method='spearman'))
 q=x.groupby(pd.qcut(x[c],4,labels=False,duplicates='drop'))['casthma_crudeprev'].mean()
 print(' quartile means',q.to_dict())
print('NYC counties',sorted(p.countyname.unique()))