import os,pandas as pd, geopandas as gpd
p=os.environ['AGENT_DATA_DIR']; df=pd.read_csv(os.path.join(p,'acs_wa.csv'),dtype='string', low_memory=False)
print('rows',len(df),'dup geoid',df.GEOID.duplicated().sum(),'nulls',df.isna().sum().to_dict())
print('state vals',df.state.value_counts(dropna=False).to_dict(),'county distinct',df.county.nunique(),'county 033 rows',sum(df.county=='033'))
print('GEOID length',df.GEOID.str.len().value_counts().to_dict(),'key consistency',((df.state+df.county+df.tract)==df.GEOID).value_counts().to_dict())
print('King sample',df[df.county=='033'].head(3).to_string(index=False))
print('value examples/extremes')
for c in ['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']:
 x=pd.to_numeric(df[c],errors='coerce'); print(c, x.isna().sum(), x.min(),x.max(),df[c].value_counts().head(6).to_dict())
g=gpd.read_file(os.path.join(p,'tracts_wa.gpkg'),layer='tracts')
print('geo king',sum(g.COUNTYFP=='033'),'county counts',g.COUNTYFP.value_counts().head().to_dict(),'dups',g.GEOID.duplicated().sum(),'invalid',(~g.geometry.is_valid).sum(),'empty',g.geometry.is_empty.sum())
print('King geo sample',g[g.COUNTYFP=='033'][['GEOID','NAME','NAMELSAD']].head().to_dict('records'))