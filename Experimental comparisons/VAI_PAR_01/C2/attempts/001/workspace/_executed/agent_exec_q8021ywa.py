import os, pandas as pd, numpy as np, geopandas as gpd, sqlite3, json, csv
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR']); w=Path(os.environ['AGENT_WORKSPACE'])
# inspect raw input metadata and quality across target geography
raw=pd.read_csv(r/'acs_pa.csv',dtype={'state':str,'county':str,'GEOID':str,'tract':str})
cols=['total_population_est','poverty_universe_est','below_poverty_est']
t=raw.query("state == '42' and county == '027'").copy()
print('input headers',list(raw.columns),'rows',len(raw),'unique IDs',raw.GEOID.nunique())
print('date-like cols',[c for c in raw if any(x in c.lower() for x in ['year','period','vintage','moe','margin','se','source'])])
print('target numeric dtypes',raw[cols].dtypes.astype(str).to_dict())
print('target noninteger counts', {c:int((t[c].dropna()%1!=0).sum()) for c in cols})
print('target negatives', {c:int((t[c]<0).sum()) for c in cols})
print('target N > universe',int((t.below_poverty_est>t.poverty_universe_est).sum()),'universe > pop',int((t.poverty_universe_est>t.total_population_est).sum()),'universe zero/pop>0',int(((t.poverty_universe_est==0)&(t.total_population_est>0)).sum()))
print('nulls county target',t[cols].isna().sum().to_dict())
print('zero/pop mismatch record',t.loc[(t.poverty_universe_est==0)&(t.total_population_est>0),['GEOID','NAME']+cols].to_dict('records'))
print('low denoms',t.loc[(t.poverty_universe_est>0)&(t.poverty_universe_est<100),['GEOID','NAME']+cols].to_dict('records'))
# raw GPKG metadata
con=sqlite3.connect(r/'tracts_pa.gpkg')
for tab in ['gpkg_contents','gpkg_geometry_columns','gpkg_spatial_ref_sys']:
 try:
  print(tab, pd.read_sql_query(f'SELECT * FROM {tab}',con).head(3).to_dict('records'))
 except Exception as e: print(tab,'error',e)
con.close()
# independent output verification
out=pd.read_csv(w/'centre_poverty_estimates.csv')
tr=out[out.area_level=='Census tract']; county=out[out.area_level=='County aggregate'].iloc[0]
print('output tract count/unique',len(tr),tr.GEOID.nunique())
print('sum fields raw',t[cols].sum().to_dict(),'csv county', {k:county[k] for k in cols})
print('rate calc raw',100*t.below_poverty_est.sum()/t.poverty_universe_est.sum(),100*t.below_poverty_est.sum()/t.total_population_est.sum())
print('rate calc csv',county.poverty_universe_rate_pct,county.total_population_rate_pct)
print('county statuses',county.reporting_status)
print('geo row',out[out.GEOID=='42027012100'][['GEOID','poverty_universe_est','poverty_universe_rate_pct','reporting_status']].to_dict('records'))
