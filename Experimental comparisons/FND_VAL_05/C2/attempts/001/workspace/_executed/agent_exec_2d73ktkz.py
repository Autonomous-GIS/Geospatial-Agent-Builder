import geopandas as gpd,pandas as pd, numpy as np, os
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(r/'hospitals.csv',low_memory=False); t=gpd.read_file(r/'tracts_wa.gpkg'); a=pd.read_csv(r/'acs_wa.csv',dtype={'GEOID':str})
wa=h[(h.state=='WA')&(h.status=='OPEN')].copy(); print('missing coords WA open',wa[['latitude','longitude']].isna().any(axis=1).sum(), 'range',wa.longitude.min(),wa.longitude.max(),wa.latitude.min(),wa.latitude.max()); print('WA names duplicates coords',wa.duplicated(['latitude','longitude']).sum())
print('county open King records:'); print(h[(h.state=='WA')&(h.county_fips==53033)&(h.status=='OPEN')][['hospital_id','name','county','latitude','longitude']].to_string(index=False))
print('King tract land/water/pop')
tk=t[(t.STATEFP=='53')&(t.COUNTYFP=='033')].copy(); print('water area max %', (tk.AWATER.astype(float)/ (tk.ALAND.astype(float)+tk.AWATER.astype(float))).max()); print('ACS pop null',a.total_population_est.isna().sum(),'negative', (a.total_population_est<0).sum()); print('population sum',a[a.GEOID.isin(tk.GEOID)].total_population_est.sum())
