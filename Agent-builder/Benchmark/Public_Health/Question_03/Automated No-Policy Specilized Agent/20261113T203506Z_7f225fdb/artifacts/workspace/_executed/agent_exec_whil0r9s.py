import pandas as pd, geopandas as gpd, os, numpy as np
D=os.environ['AGENT_DATA_DIR']
p=pd.read_csv(os.path.join(D,'places_nyc_tracts.csv'),dtype={'tractfips':str,'countyfips':str})
s=pd.read_csv(os.path.join(D,'svi_nyc_tracts.csv'),dtype={'FIPS':str,'STCNTY':str})
print('places by county'); print(p.groupby(['countyname','countyfips']).agg(n=('tractfips','size'),pop=('totalpopulation','sum'),adult=('totalpop18plus','sum'), asthma_nonnull=('casthma_crudeprev','count'),tract_min=('tractfips','min'),tract_max=('tractfips','max')).to_string())
print('svi county counts'); print(s.groupby('STCNTY').size())
for bn,cf in [('Bronx','36005'),('Brooklyn','36047'),('Queens','36081')]:
 a=p[p.countyfips==cf].copy(); a['tractfips']=a.tractfips.str.zfill(11)
 x=a.merge(s,left_on='tractfips',right_on='FIPS',how='left',indicator=True)
 print('\n',bn,'places',len(a),'SVI matched',sum(x._merge=='both'),'unmatched',sum(x._merge!='both'),'asthma miss',a.casthma_crudeprev.isna().sum())
 print('asthma stats',a.casthma_crudeprev.describe(percentiles=[.1,.25,.5,.75,.9]).to_dict())
 print('CI sample',a[['tractfips','casthma_crudeprev','casthma_crude95ci']].head(3).to_string(index=False))
 print('svi distribution'); print(x[['RPL_THEMES','RPL_THEME1','RPL_THEME2','RPL_THEME3','RPL_THEME4']].replace(-999,np.nan).describe(percentiles=[.25,.5,.75]).round(3).to_string())
 print('high asthma',a.nlargest(5,'casthma_crudeprev')[['tractfips','casthma_crudeprev','casthma_crude95ci']].to_string(index=False))
 print('low asthma',a.nsmallest(5,'casthma_crudeprev')[['tractfips','casthma_crudeprev','casthma_crude95ci']].to_string(index=False))
