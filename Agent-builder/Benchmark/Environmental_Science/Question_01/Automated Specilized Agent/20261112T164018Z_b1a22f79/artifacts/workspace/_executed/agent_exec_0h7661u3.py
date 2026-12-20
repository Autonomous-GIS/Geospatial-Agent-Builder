import os,pandas as pd,geopandas as gpd,numpy as np
D=os.environ['AGENT_DATA_DIR']; c=pd.read_csv(os.path.join(D,'epa_pm25_2024_panjny_candidate_rows.csv')); e=gpd.read_file(os.path.join(D,'pm25_2024_eligible_monitors.gpkg'))
# match all possible candidate row annual 2024 by site_key and compare value
c['site_key']=c.site_key.astype(str)
e['site_id']=e.site_id.astype(str)
x=c[c['Pollutant Standard'].eq('PM25 Annual 2024')].copy()
x['diff']=np.nan
for i,r in x.iterrows():
 mm=e.loc[e.site_id==r.site_key,'pm25_ug_m3']
 if len(mm): x.loc[i,'diff']=abs(r['Arithmetic Mean']-mm.iloc[0])
print('matches annual rows',x['diff'].notna().sum(),'exact', (x['diff']<0.00001).sum(),'unique candidate records matching monitor by any row')
print(x.loc[x['diff'].notna(),['site_key','Sample Duration','Observation Percent','Completeness Indicator','Arithmetic Mean','diff']].sort_values('site_key').head(30).to_string(index=False))
# per eligible site relation candidate
ids=set(e.site_id); print('eligible IDs absent candidate',sorted(ids-set(c.site_key)))
# state counts and monitor metrics
print(e.assign(state=e.site_id.str[:2]).groupby('state').pm25_ug_m3.agg(['count','mean','median','min','max']).round(2))
