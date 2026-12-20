import os, pandas as pd, json, hashlib, geopandas as gpd, numpy as np
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE'])
df=pd.read_csv(root/'acs_fl.csv', dtype={'state':'string','county':'string','tract':'string','GEOID':'string'})
mi=df.loc[(df.state=='12')&(df.county=='086')].copy()
for c in ['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']:
 mi[c]=pd.to_numeric(mi[c],errors='coerce')
elig=mi['median_household_income_usd_est'].notna() & np.isfinite(mi['median_household_income_usd_est'])
mi['rank']=pd.Series(pd.NA,index=mi.index,dtype='Int64')
mi.loc[elig,'rank']=mi.loc[elig,'median_household_income_usd_est'].rank(method='min',ascending=False).astype('int64')
mi['rank_status']=np.where(elig,'ranked_point_estimate','not_ranked_missing_estimate')
mi['exclusion_reason']=np.where(elig,'','Income estimate unavailable in input')
mi['income_estimate_unit']='USD per household (input field interpretation; source metadata not supplied)'
mi['geography']='Census tract, Miami-Dade County, Florida'
mi['source_period_product']='Not supplied in input'
mi['uncertainty_status']='No MOE/SE/CI or quality flag supplied'
bound=gpd.read_file(root/'tracts_fl.gpkg',layer='tracts',columns=['GEOID','STATEFP','COUNTYFP'])
bmi=bound[(bound.STATEFP=='12')&(bound.COUNTYFP=='086')]
assert mi.GEOID.is_unique and bmi.GEOID.is_unique and set(mi.GEOID)==set(bmi.GEOID)
mi=mi.sort_values(['median_household_income_usd_est','GEOID'],ascending=[False,True],na_position='last')
cols=['rank','GEOID','NAME','median_household_income_usd_est','income_estimate_unit','total_population_est','poverty_universe_est','below_poverty_est','rank_status','exclusion_reason','source_period_product','uncertainty_status']
mi[cols].to_csv(out/'income_ranking.csv',index=False,na_rep='')
valid=mi.loc[mi['rank'].notna()]; tie=valid.groupby('median_household_income_usd_est').size()
summary={'n':len(mi),'valid':int(elig.sum()),'missing':int((~elig).sum()),'valid_pct':round(float(100*elig.mean()),2),'zero_pop':int((mi.total_population_est==0).sum()),'missing_income_pop_positive':int((mi.median_household_income_usd_est.isna()&(mi.total_population_est>0)).sum()),'tie_rows':int(tie[tie>1].sum()),'tie_value_groups':int((tie>1).sum()),'largest_tie':int(tie.max()),'max':float(valid.median_household_income_usd_est.max()),'min':float(valid.median_household_income_usd_est.min()),'matched_boundary':len(bmi),'income_sha256':hashlib.sha256((out/'income_ranking.csv').read_bytes()).hexdigest()}
print(summary)
print(valid.head(7)[['rank','GEOID','NAME','median_household_income_usd_est']].to_string(index=False))
print('top repeated',tie[tie>=3].to_dict())
print('all duplicate rank examples',valid[valid.median_household_income_usd_est.duplicated(keep=False)].groupby('median_household_income_usd_est').size().sort_values(ascending=False).head(10).to_dict())
