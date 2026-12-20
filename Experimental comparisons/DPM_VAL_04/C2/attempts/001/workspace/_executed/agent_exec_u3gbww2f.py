import os, sqlite3
from pathlib import Path
import pandas as pd, geopandas as gpd, numpy as np
base=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
con=sqlite3.connect(base/'tracts_az.gpkg')
print('tables',pd.read_sql_query("select name from sqlite_master where type='table'",con).name.tolist())
for t in ['gpkg_contents','gpkg_metadata','gpkg_metadata_reference']:
 try:
  d=pd.read_sql_query(f'SELECT * FROM {t}',con)
  print(t,d.shape, d.head(3).to_dict(orient='records'))
 except Exception as e: print(t, str(e))
con.close()
# independently calculate using raw fields and verify output consistency
geo=gpd.read_file(base/'tracts_az.gpkg',layer='tracts')
acs=pd.read_csv(base/'acs_az.csv',dtype={'GEOID':'string'})
p=geo[(geo.STATEFP=='04')&(geo.COUNTYFP=='021')][['GEOID','NAMELSAD','ALAND']]
j=p.merge(acs,on='GEOID',how='left',validate='one_to_one',indicator=True)
e=j['_merge'].eq('both') & pd.to_numeric(j.median_household_income_usd_est,errors='coerce').ge(0) & np.isfinite(pd.to_numeric(j.median_household_income_usd_est,errors='coerce'))
out=pd.read_csv(ws/'results.csv',dtype={'GEOID':'string'})
print('raw/output GEOID same/order',out.GEOID.tolist()==sorted(j.GEOID.tolist()))
print('raw stats',len(j),e.sum(),(~e).sum(),pd.to_numeric(j.total_population_est)[e].sum(),pd.to_numeric(j.total_population_est)[~e].sum(),j.ALAND[e].sum(),j.ALAND[~e].sum())
print('output sums',out.groupby('income_comparison_eligible')[['total_population_est','ALAND_m2']].sum().to_dict())
print('miss joined',j['_merge'].value_counts().to_dict(),'missing income tracts',j.loc[j.median_household_income_usd_est.isna(),'GEOID'].tolist())
print('note words',len((ws/'decision_note.md').read_text().split()),'artifacts',[(x.name,x.exists(),x.stat().st_size) for x in [ws/'results.csv',ws/'decision_note.md',ws/'analysis.py']])