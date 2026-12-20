import os
W=os.environ['AGENT_WORKSPACE']; p=W+'/analysis.py'; s=open(p).read()
old="site_means=pm.groupby(keys).pm25_daily_mean.mean()\nadd('mean_of_daily_pm25_by_site_averages',float(site_means.mean()),'micrograms/m^3','Unweighted mean of physical-site 2024 daily means','Descriptive monitored values only; not population-weighted or personal exposure.')"
new="""site_means=pm.groupby(keys).pm25_daily_mean.mean()
for _, row in sites.iterrows():
    mask=(pm.site_num==row.site_num)&(pm.latitude==row.latitude)&(pm.longitude==row.longitude)
    label=str(int(row.site_num))
    add(f'site_{label}_latitude',float(row.latitude),'decimal degrees','Recorded site coordinate in pm25_daily.csv')
    add(f'site_{label}_longitude',float(row.longitude),'decimal degrees','Recorded site coordinate in pm25_daily.csv')
    add(f'site_{label}_valid_days',int(pm.loc[mask].dropna(subset=['pm25_daily_mean']).date_local.nunique()),'days','Distinct 2024 dates with non-null daily PM2.5 mean at this site')
    add(f'site_{label}_mean_pm25',float(pm.loc[mask,'pm25_daily_mean'].mean()),'micrograms/m^3','Mean 2024 daily mean for this physical site','Instrument-site descriptive value; not a resident exposure estimate.')
add('mean_of_daily_pm25_by_site_averages',float(site_means.mean()),'micrograms/m^3','Unweighted mean of physical-site 2024 daily means','Descriptive monitored values only; not population-weighted or personal exposure.')"""
assert old in s
open(p,'w').write(s.replace(old,new))
