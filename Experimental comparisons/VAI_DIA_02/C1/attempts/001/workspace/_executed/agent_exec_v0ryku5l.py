import pandas as pd, os
D=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'))
p=D[(D.state_fips==42)&(D.sample_duration=='24-HR BLK AVG')].copy(); p['year']=pd.to_datetime(p.date_local).dt.year
ks=['county_fips','site_num','poc']
sets={y:set(map(tuple,p[p.year==y][ks].drop_duplicates().values)) for y in [2023,2024]}
print('site-poc pairs',len(sets[2023]),len(sets[2024]),'common',len(sets[2023]&sets[2024]))
print('common fraction',len(sets[2023]&sets[2024])/len(sets[2023]))
