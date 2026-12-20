import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p,dtype=str); d=d[d.state_fips.str.zfill(2)=='42'].copy(); d['date']=pd.to_datetime(d.date_local); d['year']=d.date.dt.year
d=d[d.sample_duration.isin(['24 HOUR','24-HR BLK AVG'])]
pocdf=d.groupby(['county_fips','site_num','poc','year']).date_local.nunique().unstack(fill_value=0).reset_index()
for yr in [2023,2024]:
 if yr not in pocdf: pocdf[yr]=0
pocdf['eligible']=(pocdf[2023]>=274)&(pocdf[2024]>=275)
print('eligible POC',pocdf.eligible.sum(),'site count',pocdf[pocdf.eligible].groupby(['county_fips','site_num']).ngroups)
site_n=d.groupby(['county_fips','site_num','year']).date_local.nunique().unstack(fill_value=0)
site_n['site_pass']=(site_n[2023]>=274)&(site_n[2024]>=275)
sp=pocdf.groupby(['county_fips','site_num']).eligible.any().rename('pocpass').to_frame().join(site_n)
print(sp.groupby(['site_pass','pocpass']).size())
print('site pass but no POC pass:\n',sp[(sp.site_pass)&(~sp.pocpass)].to_string())
print('not site pass but POC pass:\n',sp[(~sp.site_pass)&sp.pocpass].to_string())
print('eligible POCs',pocdf[pocdf.eligible][['county_fips','site_num','poc',2023,2024]].to_string(index=False))