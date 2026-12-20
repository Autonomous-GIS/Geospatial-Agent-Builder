import os,pandas as pd,numpy as np
w=os.environ['AGENT_WORKSPACE']; r=pd.read_csv(os.path.join(w,'results.csv'))
print(r.shape, r.GEOID.nunique(),r.total_population_est.isna().sum(),r.GEOID.str.startswith('53033').all())
for rad in [5,10,20]:
 rate=r[f'known_beds_per_10000_{rad}km']; counts=r[f'open_hospitals_{rad}km']; known=r[f'facilities_with_beds_{rad}km']; miss=r[f'facilities_missing_beds_{rad}km']
 elig=(counts>0)&(known>0)&(r.total_population_est>0)
 print(rad,'no hosp',sum(counts==0),'eligible',int(elig.sum()),'no known beds but hosp',int(((counts>0)&(known==0)).sum()),'with unknown',int((miss>0).sum()),'median',rate[elig].median(),'q1',rate[elig].quantile(.25),'rate n',rate.notna().sum())
# overlap bottom quartiles 5/10/20
flags={}
for rad in [5,10,20]:
 rcol=f'known_beds_per_10000_{rad}km'; elig=(r[f'open_hospitals_{rad}km']>0)&(r[f'facilities_with_beds_{rad}km']>0)&(r.total_population_est>0)
 q=r.loc[elig,rcol].quantile(.25); flags[rad]=set(r.loc[elig & (r[rcol]<=q),'GEOID']); print('threshold',rad,q,'flags',len(flags[rad]))
print('overlap 10 with 5/20',len(flags[10]&flags[5]),len(flags[10]&flags[20]))
e=(r.known_beds_per_10000_10km.notna())
print('spearman nearest vs rate',r.loc[e,['nearest_open_hospital_km','known_beds_per_10000_10km']].corr(method='spearman').iloc[0,1])
print('count vs rate',r.loc[e,['open_hospitals_10km','known_beds_per_10000_10km']].corr(method='spearman').iloc[0,1])
print('lowflag nearest median',r.loc[r.low_known_bed_rate_bottom_quartile_10km==True,'nearest_open_hospital_km'].median(),'nonflag',r.loc[r.low_known_bed_rate_bottom_quartile_10km==False,'nearest_open_hospital_km'].median())
print('no 10 facility closest',r[r.open_hospitals_10km==0].nearest_open_hospital_km.describe().to_dict())
print('CSV columns',r.columns.tolist())
