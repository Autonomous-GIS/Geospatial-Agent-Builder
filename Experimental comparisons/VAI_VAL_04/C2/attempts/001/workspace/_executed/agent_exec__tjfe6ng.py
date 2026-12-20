import os,pathlib,pandas as pd,geopandas as gpd,numpy as np
from shapely.ops import unary_union
r=pathlib.Path(os.environ['AGENT_DATA_DIR']); w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
# independent upper check: each tract's minimum distance to any of the exact 50 site points
obs=pd.read_csv(r/'pm25_daily.csv',parse_dates=['date_local']); x=obs[(obs.state_fips==42)&(obs.date_local>='2024-01-01')&(obs.date_local<'2025-01-01')&obs.pm25_daily_mean.notna()&(obs.pm25_daily_mean>=0)]
s=x.groupby(['state_fips','county_fips','site_num'],as_index=False).agg(lon=('longitude','mean'),lat=('latitude','mean'))
t=gpd.read_file(r/'tracts_pa.gpkg'); t=t[(t.STATEFP.astype(str).str.zfill(2)=='42')&(t.COUNTYFP.astype(str).str.zfill(3)=='003')].to_crs(26918)
p=gpd.GeoDataFrame(s,geometry=gpd.points_from_xy(s.lon,s.lat),crs=4326).to_crs(26918)
dist=np.array([min(geom.distance(pt) for pt in p.geometry) for geom in t.geometry])
upper_exact=dist<=5000
print('upper intersection exact',int(upper_exact.sum()),'slack-only tracts',int(((dist>5000)&(dist<=5000.1)).sum()),'nearest bounds',float(dist.min()),float(dist.max()))
# Compare stored upper classification
csv=pd.read_csv(w/'population_claim_check.csv'); print('output',csv[['bound','population_near_monitor_sites','percent_of_county_population','tracts_in_bound']].to_dict('records'))
print('units',x.units.value_counts().to_dict(),'duration',x.sample_duration.value_counts().to_dict(),'valid 2024 row count',len(x),'negative records selected?',bool((x.pm25_daily_mean<0).any()))
print('files',[(n,(w/n).exists(),(w/n).stat().st_size if (w/n).exists() else None) for n in ['analysis.py','population_claim_check.csv','decision_note.md']])