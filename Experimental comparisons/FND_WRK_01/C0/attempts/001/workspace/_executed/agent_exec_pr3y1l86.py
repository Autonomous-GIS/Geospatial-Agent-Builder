from pathlib import Path
import os, pandas as pd, geopandas as gpd, json
from shapely.geometry import shape
root=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE'])
df=pd.read_csv(root/'pm25_daily.csv', dtype={'date_local':'string'})
df['date_local']=pd.to_datetime(df['date_local'], errors='coerce')
w=df[(df.state_fips==53)&df.date_local.ge('2024-01-01')&df.date_local.lt('2025-01-01')].dropna(subset=['pm25_daily_mean','date_local']).copy()
w['county_geoid']=w.state_fips.astype(int).astype(str).str.zfill(2)+w.county_fips.astype(int).astype(str).str.zfill(3)
# Descending concentration; stable deterministic choice if a county has tied maxima.
srt=w.sort_values(['county_geoid','pm25_daily_mean','date_local','site_num','poc'],ascending=[True,False,True,True,True])
maxrows=srt.drop_duplicates('county_geoid',keep='first').copy()
cnt=w.groupby('county_geoid').agg(n_daily_records=('pm25_daily_mean','size'),n_sites=('site_num','nunique'))
mon=w[['county_geoid','site_num','poc']].drop_duplicates().groupby('county_geoid').size().rename('n_monitor_pocs')
cnt=cnt.join(mon)
res=maxrows.merge(cnt,on='county_geoid').sort_values(['pm25_daily_mean','county_geoid'],ascending=[False,True]).reset_index(drop=True)
res.insert(0,'rank',range(1,len(res)+1))
raw=json.load(open(root/'counties.geojson'))
features=[]
for f in raw['features']:
 p=f['properties']
 if p.get('STATEFP')=='53' and p.get('GEOID') in set(res.county_geoid): features.append((p,shape(f['geometry'])))
assert len(features)==res.county_geoid.nunique()
geo=gpd.GeoDataFrame([dict(county_geoid=p['GEOID'],county=p['NAME'],geometry=g) for p,g in features],geometry='geometry',crs='EPSG:4326')
outdf=res[['rank','county_geoid','pm25_daily_mean','date_local','site_num','poc','sample_duration','observation_count','n_daily_records','n_sites','n_monitor_pocs']].copy()
outdf=outdf.rename(columns={'pm25_daily_mean':'max_daily_mean_ug_m3_lc'})
outdf['state']='Washington'; outdf['state_fips']='53'; outdf['county_fips']=outdf.county_geoid.str[-3:]
outdf['date_local']=outdf.date_local.dt.strftime('%Y-%m-%d')
outdf=outdf.merge(geo[['county_geoid','county']],on='county_geoid',how='left',validate='one_to_one')
cols=['rank','state','state_fips','county','county_fips','county_geoid','max_daily_mean_ug_m3_lc','date_local','site_num','poc','sample_duration','observation_count','n_daily_records','n_sites','n_monitor_pocs']
outdf=outdf[cols]
spatial=geo.merge(outdf,on=['county_geoid','county'],how='inner',validate='one_to_one')
spatial=gpd.GeoDataFrame(spatial,geometry='geometry',crs='EPSG:4326')
outdf.to_csv(out/'monitored_counties_2024.csv',index=False,float_format='%.6f')
spatial.to_file(out/'monitored_counties_2024.gpkg',layer='monitored_counties_2024',driver='GPKG',index=False)
print(outdf.to_string(index=False))
print('files',[(x.name,x.stat().st_size) for x in out.glob('monitored_counties_2024.*')])