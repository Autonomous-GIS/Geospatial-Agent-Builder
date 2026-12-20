from pathlib import Path
import os, pandas as pd, geopandas as gpd, json, hashlib, subprocess, sys
ws=Path(os.environ['AGENT_WORKSPACE']); data=Path(os.environ['AGENT_DATA_DIR'])
for n in ['map.png','map_data.csv','decision_note.md','analysis.py','skill_task_state.json']:
 p=ws/n; print(n,p.exists(),p.stat().st_size if p.exists() else None)
# Independently recalculate from source, not analysis output
cols=['state_fips','county_fips','site_num','poc','latitude','longitude','date_local','pm25_daily_mean','units','sample_duration']
df=pd.read_csv(data/'pm25_daily.csv',usecols=cols)
x=df[(df.state_fips==53)&(df.county_fips==33)].copy()
x['date_local']=pd.to_datetime(x.date_local,errors='coerce')
y=x[(x.date_local>='2024-01-01')&(x.date_local<'2025-01-01')]
calc=(y[y.pm25_daily_mean.notna()].groupby('site_num').date_local.nunique().rename('observed_days'))
a=pd.read_csv(ws/'map_data.csv').set_index('site_num')
print('source target row count',len(y),'null means',y.pm25_daily_mean.isna().sum(),'date range',y.date_local.min(),y.date_local.max())
print('units',y.units.value_counts().to_dict(),'durations',y.sample_duration.value_counts().to_dict())
print('independent day counts',calc.to_dict())
print('csv counts',a.observed_days.to_dict())
print('match',calc.sort_index().equals(a.observed_days.sort_index()),'pct match',((100*calc/366).sort_index()-a.completeness_pct.sort_index()).abs().max())
print('class counts',a.coverage_class.value_counts().to_dict(),'wordcount',len((ws/'decision_note.md').read_text().split()))
# county-site geographic check again
regs=gpd.read_file(data/'counties.geojson')
c=regs[(regs.STATEFP.astype(str)=='53')&(regs.COUNTYFP.astype(str).str.zfill(3)=='033')]
pts=gpd.GeoDataFrame(a.reset_index(),geometry=gpd.points_from_xy(a.reset_index().longitude,a.reset_index().latitude),crs='EPSG:4326')
print('county features',len(c),'county crs',c.crs,'site points in polygon',pts.geometry.apply(c.geometry.iloc[0].covers).to_list())
from PIL import Image
im=Image.open(ws/'map.png'); print('image',im.format, im.size, im.mode)
print('image checksum',hashlib.sha256((ws/'map.png').read_bytes()).hexdigest())
