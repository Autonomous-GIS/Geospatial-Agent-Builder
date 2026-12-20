import os, pandas as pd, geopandas as gpd, numpy as np, json
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
p=pd.read_csv(os.path.join(D,'places_nyc_tracts.csv'),dtype={'tractfips':str})
s=pd.read_csv(os.path.join(D,'svi_nyc_tracts.csv'),dtype={'FIPS':str})
p=p[p.countyname.isin(['Bronx','Kings','Queens'])].copy()
print('places borough n',p.groupby('countyname').size().to_dict(),'total',len(p))
print('svi borough n',s[s.STCNTY.astype(str).isin(['36005','36047','36081'])].groupby('STCNTY').size().to_dict())
print('FIPS overlap',len(set(p.tractfips)&set(s.FIPS)), 'places no svi',len(set(p.tractfips)-set(s.FIPS)), 'svi no places in counties',len(set(s.loc[s.STCNTY.astype(str).isin(['36005','36047','36081']),'FIPS'])-set(p.tractfips)))
print('SVI vals and missing sentinels',s[['RPL_THEMES','RPL_THEME1','RPL_THEME2','RPL_THEME3','RPL_THEME4']].describe().round(3).to_string())
print('SVI neg counts', (s[['RPL_THEMES','RPL_THEME1','RPL_THEME2','RPL_THEME3','RPL_THEME4']]<0).sum().to_dict())
# summary by borough, including direct area metrics; weighted adult pop approximation
x=p.merge(s[['FIPS','RPL_THEMES','RPL_THEME1','RPL_THEME2','RPL_THEME3','RPL_THEME4']],left_on='tractfips',right_on='FIPS',how='left',validate='one_to_one')
x['asthma']=pd.to_numeric(x.casthma_crudeprev,errors='coerce')
x['adultpop']=pd.to_numeric(x.totalpop18plus,errors='coerce')
for c in ['RPL_THEMES','RPL_THEME1','RPL_THEME2','RPL_THEME3','RPL_THEME4']:
 x[c]=pd.to_numeric(x[c],errors='coerce').mask(lambda z:z<0)
print('missing/asthma',x.asthma.isna().sum(), 'SVI null total',x.RPL_THEMES.isna().sum())
for b,g in x.groupby('countyname'):
 print('\n',b,'n',len(g),'valid asthma',g.asthma.notna().sum(),'adultpop sum',g.adultpop.sum())
 print('asthma mean/median/sd/min/max/q25/q75',g.asthma.mean(),g.asthma.median(),g.asthma.std(),g.asthma.min(),g.asthma.max(),g.asthma.quantile(.25),g.asthma.quantile(.75))
 print('adult-weighted mean',np.average(g.asthma,weights=g.adultpop))
 print('SVI stats',g[['RPL_THEMES','RPL_THEME1','RPL_THEME2','RPL_THEME3','RPL_THEME4']].median().round(3).to_dict())
 print('SVI high >.75', (g.RPL_THEMES>=.75).sum(),'asthma top quartile avg',g.loc[g.asthma>=g.asthma.quantile(.75),'asthma'].mean())
 print('top asthma',g.nlargest(5,'asthma')[['tractfips','asthma','casthma_crude95ci','RPL_THEMES','RPL_THEME1','RPL_THEME2','RPL_THEME3','RPL_THEME4']].to_string(index=False))
 print('bottom asthma',g.nsmallest(5,'asthma')[['tractfips','asthma','casthma_crude95ci','RPL_THEMES']].to_string(index=False))
