from pathlib import Path
import os, pandas as pd, geopandas as gpd, json
from shapely.geometry import shape
root=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE'])
df=pd.read_csv(root/'pm25_daily.csv', dtype={'date_local':'string'})
df['date_local']=pd.to_datetime(df['date_local'], errors='coerce')
w=df[(df.state_fips==53)&df.date_local.ge('2024-01-01')&df.date_local.lt('2025-01-01')].copy()
w=w.dropna(subset=['pm25_daily_mean','date_local'])
w['county_geoid']=w.state_fips.astype(int).astype(str).str.zfill(2)+w.county_fips.astype(int).astype(str).str.zfill(3)
# Per-county maximum, deterministic tie-break (earliest date, then site/Poc); retaining max source row
sort_cols=['county_geoid','pm25_daily_mean','date_local','site_num','poc']
sorted_rows=w.sort_values(sort_cols, ascending=[True,False,True,True,True])
maxrows=sorted_rows.drop_duplicates('county_geoid', keep='first').copy()
counts=w.groupby('county_geoid').agg(n_daily_records=('pm25_daily_mean','size'), n_sites=('site_num','nunique'), n_monitor_pocs=('poc','size'))
# replace monitor count with unique site_num/poc pairs
counts['n_monitor_pocs']=w.groupby('county_geoid').apply(lambda x:x[['site_num','poc']].drop_duplicates().shape[0],include_groups=False)
res=maxrows.merge(counts,on='county_geoid').sort_values(['pm25_daily_mean','county_geoid'],ascending=[False,True]).reset_index(drop=True)
res.insert(0,'rank',range(1,len(res)+1))
# county shapes from supplied GeoJSON
raw=json.load(open(root/'counties.geojson'))
features=[]
for f in raw['features']:
 p=f['properties']
 if p.get('STATEFP')=='53' and p.get('GEOID') in set(res.county_geoid):
  features.append((p, shape(f['geometry'])))
print('matched geometry',len(features),'expected',len(res))
geo=pd.DataFrame([p for p,g in features]); geo['geometry']=[g for p,g in features]
geo=gpd.GeoDataFrame(geo,geometry='geometry',crs='EPSG:4326')
# select useful source data columns, county attributes
names=geo[['GEOID','NAME','geometry']].rename(columns={'GEOID':'county_geoid','NAME':'county'})
# convert to output schema
outdf=res[['rank','county_geoid','pm25_daily_mean','date_local','site_num','poc','sample_duration','observation_count','n_daily_records','n_sites','n_monitor_pocs']].copy()
outdf['state']='Washington'
outdf['state_fips']='53'
outdf['county_fips']=outdf.county_geoid.str[-3:]
outdf['date_local']=outdf.date_local.dt.strftime('%Y-%m-%d')
outdf=outdf.merge(names.drop(columns='geometry'),on='county_geoid',how='left',validate='one_to_one')
outdf=outdf[['rank','state','state_fips','county','county_fips','county_geoid','max_daily_mean_ug_m3_lc','date_local','site_num','poc','sample_duration','observation_count','n_daily_records','n_sites','n_monitor_pocs']].rename(columns={'pm25_daily_mean':'max_daily_mean_ug_m3_lc'})
# issue rename happened after explicit list; create field corrected
