import pandas as pd, numpy as np, geopandas as gpd, os
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE'])
df=pd.read_csv(root/'acs_fl.csv', dtype={'GEOID':'string','state':'string','county':'string','tract':'string'})
# County FIPS 12086: Florida state 12, Miami-Dade county 086
mi=df.loc[(df['state']=='12') & (df['county']=='086')].copy()
mi['income_estimate_usd']=pd.to_numeric(mi['median_household_income_usd_est'], errors='coerce')
# Ranking on unrounded available numeric values, high to low; tied values share competition rank.
mi['rank']=mi['income_estimate_usd'].rank(method='min', ascending=False, na_option='keep').astype('Int64')
mi['tract_name']=mi['NAME'].str.split(';',n=1).str[0]
result=mi[['rank','GEOID','tract_name','income_estimate_usd']].sort_values(['rank','GEOID'], ascending=[True,True], na_position='last').reset_index(drop=True)
result.to_csv(out/'income_ranking.csv', index=False, na_rep='')
# Geospatial ID coverage audit
geo=gpd.read_file(root/'tracts_fl.gpkg', columns=['GEOID','STATEFP','COUNTYFP'])
geo=geo[(geo.STATEFP=='12')&(geo.COUNTYFP=='086')]
ids=set(mi.GEOID.dropna().astype(str)); gids=set(geo.GEOID.dropna().astype(str))
valid=mi.income_estimate_usd.notna()
counts=mi.loc[valid,'income_estimate_usd'].value_counts()
# important summary
print('rows',len(mi),'unique ids',mi.GEOID.nunique(),'valid',int(valid.sum()),'missing',int((~valid).sum()))
print('geom',len(geo),'unique',geo.GEOID.nunique(),'id difference',len(ids-gids),len(gids-ids))
print('unique estimates',mi.income_estimate_usd.nunique(),'ties groups',int((counts>1).sum()),'extra tied rows',int((counts[counts>1]-1).sum()), 'max tie',counts.max())
print('quartiles',mi.income_estimate_usd.quantile([0,.25,.5,.75,1]).to_dict())
print('first 8',result.head(8).to_string(index=False)); print('last ranked',result[result['rank'].notna()].tail(5).to_string(index=False))
print('ties >= 250k',mi[mi.income_estimate_usd>=250000][['GEOID','NAME','income_estimate_usd','rank']].to_string(index=False))
print('csv',out/'income_ranking.csv', (out/'income_ranking.csv').stat().st_size)
