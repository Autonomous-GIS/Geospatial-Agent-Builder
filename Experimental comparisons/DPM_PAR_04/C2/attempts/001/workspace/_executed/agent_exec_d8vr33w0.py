import os,json,pandas as pd
from pathlib import Path
from shapely.geometry import shape,Point
root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
df=pd.read_csv(root/'pm25_daily.csv',dtype={'state_fips':'string','county_fips':'string','site_num':'string','poc':'string'})
df['date_local']=pd.to_datetime(df.date_local,errors='coerce')
x=df[df.date_local.dt.year.eq(2024)].copy()
ft=next(z for z in json.load(open(root/'counties.geojson'))['features'] if z['properties']['GEOID']=='48453'); poly=shape(ft['geometry'])
mask=(x.state_fips.str.zfill(2)=='48')&(x.county_fips.str.zfill(3)=='453')
y=x[mask].copy()
inside=[poly.covers(Point(lon,lat)) if pd.notna(lon) and pd.notna(lat) else False for lat,lon in zip(y.latitude,y.longitude)]
y=y[inside].copy(); y['sitekey']=y.state_fips.str.zfill(2)+'-'+y.county_fips.str.zfill(3)+'-'+y.site_num.str.zfill(4)
print('POC distinct global',y.poc.nunique(),'values',sorted(y.poc.dropna().unique().tolist()))
print(y.groupby('sitekey').poc.agg(lambda z:sorted(z.dropna().unique().tolist())).to_string())
print('poc-site pairs',y[['sitekey','poc']].drop_duplicates().shape[0])
print('dup site-date-poc',y.duplicated(['sitekey','date_local','poc']).sum())
print('units', y.units.value_counts(dropna=False).to_dict())
print('durations', y.sample_duration.value_counts(dropna=False).to_dict())
print('value range', y.pm25_daily_mean.min(), y.pm25_daily_mean.max(), 'null',y.pm25_daily_mean.isna().sum())
# key missing, coordinate anomalies, unique exact by site, coordinate keys
print('null ID fields',y[['state_fips','county_fips','site_num']].isna().sum().to_dict(),'null coords',y[['latitude','longitude']].isna().sum().to_dict())
print('results file:'); print(pd.read_csv(ws/'results.csv').to_string(index=False))
