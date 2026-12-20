import os,pandas as pd
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); d=pd.read_csv(root/'pm25_daily.csv',dtype={'state_fips':'string','county_fips':'string','site_num':'string','poc':'string'}); d['date_local']=pd.to_datetime(d.date_local)
d=d[(d.date_local.dt.year==2024)&(d.state_fips.str.zfill(2)=='48')&(d.county_fips.str.zfill(3)=='453')]
d['id']=d.state_fips.str.zfill(2)+'-'+d.county_fips.str.zfill(3)+'-'+d.site_num.str.zfill(4);d['xy4']=d.latitude.round(4).astype(str)+'|'+d.longitude.round(4).astype(str)
print(d.groupby(['id','poc']).agg(n=('date_local','size'),lat=('latitude','nunique'),lon=('longitude','nunique'),keys=('xy4','nunique'),latmin=('latitude','min'),latmax=('latitude','max'),lonmin=('longitude','min'),lonmax=('longitude','max')).to_string())
print('IDs',d.id.nunique(),'coord keys',d.xy4.nunique(),'ID-to-coord distinct')
print(d[['id','xy4']].drop_duplicates().groupby('xy4').id.apply(list).to_string())