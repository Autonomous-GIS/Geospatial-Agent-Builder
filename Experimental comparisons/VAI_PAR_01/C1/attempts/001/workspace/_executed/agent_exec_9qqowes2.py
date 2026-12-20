import os, pandas as pd, geopandas as gpd, numpy as np
indir=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
acs=pd.read_csv(os.path.join(indir,'acs_pa.csv'),dtype={'GEOID':str})
geo=gpd.read_file(os.path.join(indir,'tracts_pa.gpkg'))
centre=acs.loc[acs['GEOID'].str.startswith('42027')].copy()
polys=geo.loc[(geo.STATEFP=='42')&(geo.COUNTYFP=='027')].copy()
assert centre.GEOID.is_unique and polys.GEOID.is_unique
assert set(centre.GEOID)==set(polys.GEOID), (len(centre),len(polys),set(centre.GEOID)^set(polys.GEOID))
assert len(centre)==41
numeric=['total_population_est','poverty_universe_est','below_poverty_est']
assert centre[numeric].notna().all().all()
assert (centre[numeric]>=0).all().all()
assert (centre.below_poverty_est<=centre.poverty_universe_est).all()
centre['total_pop_denominator_rate_pct']=100*centre.below_poverty_est/centre.total_population_est
centre['poverty_universe_rate_pct']=np.where(centre.poverty_universe_est>0,100*centre.below_poverty_est/centre.poverty_universe_est,np.nan)
centre['geography_type']='Census tract'
# Select tidy output with both definitions, and the appropriate report measure indicated.
cols=['geography_type','GEOID','NAME','total_population_est','poverty_universe_est','below_poverty_est','total_pop_denominator_rate_pct','poverty_universe_rate_pct']
tracts=centre[cols].copy()
totals=centre[numeric].sum()
summary={'geography_type':'County aggregate','GEOID':'42027','NAME':'Centre County, Pennsylvania',
         'total_population_est':totals.total_population_est,
         'poverty_universe_est':totals.poverty_universe_est,
         'below_poverty_est':totals.below_poverty_est,
         'total_pop_denominator_rate_pct':100*totals.below_poverty_est/totals.total_population_est,
         'poverty_universe_rate_pct':100*totals.below_poverty_est/totals.poverty_universe_est}
outdf=pd.concat([pd.DataFrame([summary]),tracts],ignore_index=True)[cols]
# preserve IDs as strings and full precision
path=os.path.join(out,'centre_poverty_estimates.csv'); outdf.to_csv(path,index=False,float_format='%.6f')
print('wrote',path,'rows',len(outdf)); print(outdf.head(4).to_string(index=False)); print('county',summary)
