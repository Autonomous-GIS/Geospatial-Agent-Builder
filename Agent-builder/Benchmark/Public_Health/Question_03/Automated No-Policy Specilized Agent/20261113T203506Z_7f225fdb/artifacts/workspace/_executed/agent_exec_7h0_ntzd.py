import pandas as pd, geopandas as gpd, os, numpy as np, json
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
p=pd.read_csv(os.path.join(D,'places_nyc_tracts.csv'),dtype={'tractfips':str,'countyfips':str})
s=pd.read_csv(os.path.join(D,'svi_nyc_tracts.csv'),dtype={'FIPS':str,'STCNTY':str})
rows=[]
for bn,cf in [('Bronx','36005'),('Brooklyn','36047'),('Queens','36081')]:
 a=p[p.countyfips==cf].copy()
 a['tractfips']=a.tractfips.str.zfill(11)
 x=a.merge(s,left_on='tractfips',right_on='FIPS',how='left')
 row={'borough':bn,'tracts_with_asthma':len(a),'asthma_mean':a.casthma_crudeprev.mean(),'asthma_median':a.casthma_crudeprev.median(),'asthma_min':a.casthma_crudeprev.min(),'asthma_max':a.casthma_crudeprev.max(),'asthma_q25':a.casthma_crudeprev.quantile(.25),'asthma_q75':a.casthma_crudeprev.quantile(.75)}
 for col in ['RPL_THEMES','RPL_THEME1','RPL_THEME2','RPL_THEME3','RPL_THEME4']:
  z=x[col].replace(-999,np.nan)
  row[col+'_valid']=z.count(); row[col+'_missing']=z.isna().sum(); row[col+'_median']=z.median(); row[col+'_mean']=z.mean()
 rows.append(row)
print(pd.DataFrame(rows).round(3).to_string(index=False))
# SVI top 20% among valid within borough, counts and asthma median in upper/lower composite ranks (purely within input)
for bn,cf in [('Bronx','36005'),('Brooklyn','36047'),('Queens','36081')]:
 a=p[p.countyfips==cf].copy(); a.tractfips=a.tractfips.str.zfill(11)
 x=a.merge(s,left_on='tractfips',right_on='FIPS')
 x['RPL_THEMES']=x.RPL_THEMES.replace(-999,np.nan)
 valid=x.dropna(subset=['RPL_THEMES'])
 q20=valid.RPL_THEMES.quantile(.8); q80=valid.RPL_THEMES.quantile(.2)
 print(bn,'valid composite',len(valid),'within borough Q20/Q80',round(q80,3),round(q20,3),'high group n',sum(valid.RPL_THEMES>=q20),'asthma med high',round(valid.loc[valid.RPL_THEMES>=q20,'casthma_crudeprev'].median(),2),'low group n',sum(valid.RPL_THEMES<=q80),'asthma med low',round(valid.loc[valid.RPL_THEMES<=q80,'casthma_crudeprev'].median(),2),'spearman',round(valid[['RPL_THEMES','casthma_crudeprev']].corr(method='spearman').iloc[0,1],3))
