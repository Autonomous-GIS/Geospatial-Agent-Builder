import pandas as pd, geopandas as gpd, os
D=os.environ['AGENT_DATA_DIR']; c=pd.read_csv(D+'/acs_az.csv',dtype={'GEOID':'string'}); g=gpd.read_file(D+'/tracts_az.gpkg')
c['GEOID11']=c.GEOID.str.zfill(11); p=c[(c.state==4)&(c.county==21)].copy(); gg=g[(g.STATEFP.astype(str).str.zfill(2)=='04')&(g.COUNTYFP.astype(str).str.zfill(3)=='021')].copy();
print(p.GEOID11.head().tolist(),gg.GEOID.head().tolist()); print('match',p.GEOID11.isin(gg.GEOID).sum(),len(p),gg.GEOID.isin(p.GEOID11).sum(),len(gg))
merged=p.merge(gg[['GEOID','ALAND']],left_on='GEOID11',right_on='GEOID',validate='one_to_one'); merged['eligible']=merged.median_household_income_usd_est.notna()
merged['land_km2']=merged.ALAND/1e6
for label,x in [('eligible',merged[merged.eligible]),('excluded',merged[~merged.eligible]),('total',merged)]: print(label,len(x),x.total_population_est.sum(),x.ALAND.sum(),x.land_km2.sum(), 'pct pop',x.total_population_est.sum()/merged.total_population_est.sum())
print('income min max median',merged.median_household_income_usd_est.min(),merged.median_household_income_usd_est.max(),merged.median_household_income_usd_est.median())
print('pinal tract area sqkm',merged.land_km2.describe().to_dict())