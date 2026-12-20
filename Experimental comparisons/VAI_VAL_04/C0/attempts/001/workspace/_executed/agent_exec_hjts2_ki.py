import pandas as pd, os
p=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'),parse_dates=['date_local']);d=p[(p.date_local.dt.year==2024)&p.state_fips.eq(42)]
print(d.sample_duration.value_counts().to_dict(),d.pm25_daily_mean.isna().sum(),d.units.unique())
print('same station coordinate var',d.groupby(['county_fips','site_num']).agg(latn=('latitude','nunique'),lonn=('longitude','nunique')).max().to_dict())