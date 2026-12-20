import pandas as pd, geopandas as gpd, os
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
df=pd.read_csv(root/'pm25_daily.csv')
x=df.loc[(df.state_fips==53)&(df.county_fips==33)].copy()
x['date_local']=pd.to_datetime(x.date_local,errors='coerce')
y=x[x.date_local.dt.year==2024]
print('King records/year:',x.groupby(x.date_local.dt.year).size().to_dict())
print('King 2024 rows',len(y),'null value',y.pm25_daily_mean.isna().sum(),'dates range',y.date_local.min(),y.date_local.max())
print('records/site',y.groupby('site_num').size().to_dict())
print('distinct site coords/POC',y.groupby('site_num').agg(n_dates=('date_local','nunique'),n_poc=('poc','nunique'),lat=('latitude','first'),lon=('longitude','first'),duration=('sample_duration',lambda z: ','.join(sorted(set(z)))),units=('units',lambda z: ','.join(sorted(set(z))))).to_string())
print('POC day records duplicates',y.duplicated(['site_num','poc','date_local']).sum())
print('unique station location duplicates?',y.groupby('site_num')[['latitude','longitude']].nunique().max().to_dict())
print('value range',y.pm25_daily_mean.min(),y.pm25_daily_mean.max())
reg=gpd.read_file(root/'counties.geojson')
print('crs',reg.crs,'county',reg.loc[(reg.STATEFP=='53')&(reg.COUNTYFP=='033'),['GEOID','NAME','geometry']].shape)
print(reg.loc[(reg.STATEFP=='53')&(reg.COUNTYFP=='033'),['GEOID','NAME']].to_string(index=False))