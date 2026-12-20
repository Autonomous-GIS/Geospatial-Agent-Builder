import pandas as pd,os
r=pd.read_csv(os.path.join(os.environ['AGENT_WORKSPACE'],'results.csv'))
print(r[(r.analysis=='primary_24hr_block_average')][['metric','broward_minus_miami_dade']].to_string(index=False))
# quick identify exact counts via csv inputs
x=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'));x=x[(x.state_fips==12)&x.county_fips.isin([11,86])&x.date_local.str.startswith('2024')&(x.sample_duration=='24-HR BLK AVG')]
p=x.pivot_table(index='date_local',columns=['county_fips','site_num'],values='pm25_daily_mean')
a=pd.DataFrame({c:p[c].mean(axis=1) for c in [86,11]}); diff=a[86]-a[11]
print(len(diff), (diff>0).mean(),(diff==0).mean(),(diff<0).mean())
