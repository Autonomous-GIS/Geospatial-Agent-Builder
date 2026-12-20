import os, pandas as pd, geopandas as gpd
p=os.environ['AGENT_DATA_DIR']; tab=pd.read_csv(os.path.join(p,'acs_wa.csv'),dtype={'GEOID':str}); geo=gpd.read_file(os.path.join(p,'tracts_wa.gpkg'),columns=['GEOID','COUNTYFP','INTPTLAT'])
print('table rows',len(tab),'geo rows',len(geo),'geo ID duplicates',geo.GEOID.duplicated().sum(),'tab dup',tab.GEOID.duplicated().sum())
print('King tab',tab[tab.county==33].shape,'King geos',geo[geo.COUNTYFP=='033'].shape, 'county vals',tab.county.dtype,tab.county.unique()[:10])
k=tab[tab.county==33]
print(k[['NAME','GEOID','median_household_income_usd_est','poverty_universe_est','below_poverty_est']].head(5).to_string(index=False))
print('missing King',k.isna().sum().to_dict()); print('negative or invalid', ((k.below_poverty_est<0)|(k.below_poverty_est>k.poverty_universe_est)).sum())
print('income null',k.median_household_income_usd_est.isna().sum(),'poverty zero denominator',(k.poverty_universe_est==0).sum())
print('latitude dtype',geo.INTPTLAT.dtype,geo[geo.COUNTYFP=='033'].INTPTLAT.head())