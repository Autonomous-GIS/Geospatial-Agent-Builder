import pandas as pd, geopandas as gpd, os
D=os.environ['AGENT_DATA_DIR']; c=pd.read_csv(D+'/acs_az.csv'); g=gpd.read_file(D+'/tracts_az.gpkg')
print(c.dtypes.to_string()); print('\nnulls\n',c.isna().sum().to_string())
p=c[c.county.eq(21)]
print('pinal',len(p),p[['GEOID','NAME','total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']].to_string(index=False))
print('geo pinal',sum(g.COUNTYFP.astype(str).str.zfill(3).eq('021')))
print('acs ids',p.GEOID.astype(str).head(), 'shape')