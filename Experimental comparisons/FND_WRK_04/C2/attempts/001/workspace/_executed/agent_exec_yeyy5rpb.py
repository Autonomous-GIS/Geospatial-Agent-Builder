import pandas as pd,numpy as np,pathlib,os,hashlib,platform
p=pathlib.Path(os.environ['AGENT_DATA_DIR']);D=pd.read_csv(p/'pm25_daily.csv');D['date']=pd.to_datetime(D.date_local,errors='raise');loc=['state_fips','county_fips','site_num']
blk=D[D.sample_duration=='24-HR BLK AVG']
print('all rows',len(D),'nulls',int(D.isna().sum().sum()),'finite',bool(np.isfinite(D.pm25_daily_mean).all()),'date range',D.date.min().date(),D.date.max().date(),'years',D.date.dt.year.value_counts().sort_index().to_dict(),'units',D.units.unique().tolist(),'states',D.state_fips.value_counts().to_dict())
print('exact duplicate rows',int(D.duplicated().sum()),'dup keys within duration',int(D.duplicated(loc+['poc','date_local','sample_duration'],keep=False).sum()),'block rows',len(blk),'block negatives',int((blk.pm25_daily_mean<0).sum()),'block pocs',blk.poc.nunique())
print('block rows by focus state',blk[blk.state_fips.isin([42,53])].groupby('state_fips').size().to_dict())
print('block location days',blk.groupby(['state_fips','county_fips','site_num','date_local']).ngroups)
coord=blk.groupby(loc).agg(lat_n=('latitude','nunique'),lon_n=('longitude','nunique'),lat_min=('latitude','min'),lat_max=('latitude','max'),lon_min=('longitude','min'),lon_max=('longitude','max'))
print('locations coord variable',int(((coord.lat_n>1)|(coord.lon_n>1)).sum()),'max coordinate range',float((coord.lat_max-coord.lat_min).max()),float((coord.lon_max-coord.lon_min).max()))
for st in [42,53]:
 b=blk[blk.state_fips==st]; sd=b.groupby(['state_fips','county_fips','site_num','date_local']).pm25_daily_mean.mean().reset_index();sd['year']=pd.to_datetime(sd.date_local).dt.year
 cov=sd.groupby(loc+['year']).size().unstack('year'); common=cov.dropna(); core=common[(common[2023]>=300)&(common[2024]>=300)]
 print(st,'locations',b[loc].drop_duplicates().shape[0],'common',len(common),'eligible',len(core),'days core',sd.set_index(loc).loc[core.index].groupby('year').size().to_dict(),'coverage eligible minmax',core.min().to_dict(),core.max().to_dict(),'negative daily values in all',int((sd.pm25_daily_mean<0).sum()))
print('sha256', {f:hashlib.sha256((p/f).read_bytes()).hexdigest() for f in ['pm25_daily.csv','county_population.csv','counties.geojson']})