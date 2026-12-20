import os,pathlib,pandas as pd,numpy as np,subprocess,json
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); data=pathlib.Path(os.environ['AGENT_DATA_DIR'])
df=pd.read_csv(data/'pm25_daily.csv',parse_dates=['date_local']); x=df[(df.state_fips==42)&(df.date_local.dt.year==2024)].copy(); keys=['state_fips','county_fips','site_num']
pd1=x.groupby(keys+['poc','date_local'],as_index=False).agg(pm25_poc_day=('pm25_daily_mean','mean'))
sd=pd1.groupby(keys+['date_local'],as_index=False).agg(pm25_site_day=('pm25_poc_day','mean'))
a=sd.groupby(keys,as_index=False).agg(pm25_2024_mean=('pm25_site_day','mean'),valid_days=('date_local','nunique'))
b=pd.read_csv(w/'map_data.csv')
b['county_fips']=b.county_fips5.str[-3:].astype(int)
chk=a.merge(b,on=keys,suffixes=('_ind','_csv'),validate='one_to_one')
print('independent compare sites',len(chk),'mean max abs delta',np.abs(chk.pm25_2024_mean_ind-chk.pm25_2024_mean_csv).max(),'days equal',(chk.valid_days_ind==chk.valid_days_csv).all())
coords=b[['longitude','latitude']].to_numpy(); # approximate local metric
lat=coords[:,1]; lon=coords[:,0]
from scipy.spatial.distance import pdist, squareform
# local equirectangular meters centered PA
xy=np.c_[lon*111320*np.cos(np.deg2rad(lat.mean())),lat*111320]
dm=squareform(pdist(xy)); np.fill_diagonal(dm,np.inf)
i,j=np.unravel_index(np.argmin(dm),dm.shape); print('min site spacing m',round(dm[i,j],1),b.iloc[i].site_id,b.iloc[j].site_id)
r=subprocess.run(['python','analysis.py'],cwd=w,env=os.environ,capture_output=True,text=True); print('rerun',r.returncode); print(r.stdout[:500]); print('stderr',r.stderr[:500])