import pandas as pd, os
D=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'))
a=D[(D.state_fips==42)&D.date_local.str.startswith('2024')]
k=['county_fips','site_num','poc','date_local']
piv=a.pivot_table(index=k,columns='sample_duration',values='pm25_daily_mean',aggfunc='size',fill_value=0)
print(piv.gt(0).value_counts().to_string())
print('poc first 24h sites',a[a.sample_duration=='24 HOUR'].groupby(['county_fips','site_num']).agg(n=('date_local','size'),pocs=('poc','unique')).head(25).to_string())